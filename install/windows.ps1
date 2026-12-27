# Gives the desktop, the drives and the user folders the icons of Impossible Icons, for the person who is signed in alone, and
# takes them back. It needs no administrator. Install.cmd and Remove.cmd start it; by hand:
#   powershell -ExecutionPolicy Bypass -File windows.ps1            sets the icons
#   powershell -ExecutionPolicy Bypass -File windows.ps1 -Remove    brings back exactly what was there
# -List says what would change and changes nothing. -Branch and -Folders are for the tests: another branch of the registry of this
# person, and a folder that holds the user folders; -Keep is where the icons then stay.
param([switch]$Remove, [switch]$List, [switch]$Wait, [string]$Branch = 'Software', [string]$Folders = '', [string]$Keep = '')
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2

$Root = if ($Keep) { $Keep } else { Join-Path $env:LOCALAPPDATA 'Impossible Icons' }     # the icons stay here, so the download may go
$Record = Join-Path $Root 'before.json'
$Classes = "$Branch\Microsoft\Windows\CurrentVersion\Explorer\CLSID"
$Drives = "$Branch\Classes\Applications\Explorer.exe\Drives"
$Hive = [Microsoft.Win32.Registry]::CurrentUser

# --- what gets an icon ---

function Get-Places {
  # Each value of the registry: its key, its name and the icon.
  foreach ($row in @(
      @('{20D04FE0-3AEA-1069-A2D8-08002B30309D}', '', 'computer'), @('{645FF040-5081-101B-9F08-00AA002F954E}', '', 'recycle_bin_empty'),
      @('{645FF040-5081-101B-9F08-00AA002F954E}', 'empty', 'recycle_bin_empty'), @('{645FF040-5081-101B-9F08-00AA002F954E}', 'full', 'recycle_bin_full'),
      @('{F02C1A0D-BE21-4350-88B0-7367FC96EF3C}', '', 'network'), @('{59031a47-3f72-44a7-89c5-5595fe6b30ee}', '', 'user_folder'),
      @('{5399E694-6CE5-4D6C-8FCE-1D8870FDCBA0}', '', 'control_panel'))) {
    @{ path = "$Classes\$($row[0])\DefaultIcon"; name = $row[1]; icon = $row[2] }
  }
  foreach ($drive in [IO.DriveInfo]::GetDrives()) {
    $icon = switch ("$($drive.DriveType)") { 'Fixed' { 'drive_fixed' } 'Removable' { 'drive_removable' } 'CDRom' { 'drive_optical' } 'Network' { 'drive_network' } default { '' } }
    if ("$($drive.Name)" -eq "$env:SystemDrive\") { $icon = 'drive_system' }
    if ($icon) { @{ path = "$Drives\$($drive.Name[0])\DefaultIcon"; name = ''; icon = $icon } }
  }
}

function Get-Folders {
  # Each user folder that is there, and its icon. Their names are asked of Windows, because a person can move them.
  $said = $Hive.OpenSubKey('Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders')
  try {
    foreach ($row in @(@('Desktop', 'Desktop', 'folder_desktop'), @('Personal', 'Documents', 'folder_documents'), @('{374DE290-123F-4565-9164-39C4925E467B}', 'Downloads', 'folder_downloads'),
        @('My Music', 'Music', 'folder_music'), @('My Pictures', 'Pictures', 'folder_pictures'), @('My Video', 'Videos', 'folder_videos'), @('Favorites', 'Favorites', 'folder_favorites'))) {
      $path = if ($Folders) { Join-Path $Folders $row[1] } else { [Environment]::ExpandEnvironmentVariables("$($said.GetValue($row[0], ''))") }
      if ($path -and (Test-Path -LiteralPath $path -PathType Container)) { @{ path = $path; icon = $row[2] } }
    }
  } finally { if ($said) { $said.Close() } }
}

# --- the registry ---

function Read-Value($path, $name) {
  $key = $Hive.OpenSubKey($path)
  if (!$key) { return $null }
  try { if (@($key.GetValueNames()) -contains $name) { @{ kind = "$($key.GetValueKind($name))"; value = "$($key.GetValue($name, $null, 'DoNotExpandEnvironmentNames'))" } } } finally { $key.Close() }
}

function Write-Value($path, $name, $what) {
  $key = $Hive.CreateSubKey($path)
  try { $key.SetValue($name, $what.value, $what.kind) } finally { $key.Close() }
}

function Remove-Value($path, $name, $until) {
  # The value, and each key above it that is empty then, down to UNTIL, which was there before.
  $key = $Hive.OpenSubKey($path, $true)
  if ($key) { try { $key.DeleteValue($name, $false) } finally { $key.Close() } }
  while ($path -ne $until -and $path.Contains('\')) {
    $key = $Hive.OpenSubKey($path)
    if ($key) { try { $more = $key.ValueCount + $key.SubKeyCount } finally { $key.Close() }; if ($more) { return }; $Hive.DeleteSubKey($path, $false) }
    $path = $path.Substring(0, $path.LastIndexOf('\'))
  }
}

function Get-Standing($path) {
  # The nearest key on the way to PATH that is there.
  while ($path.Contains('\')) { $key = $Hive.OpenSubKey($path); if ($key) { $key.Close(); return $path }; $path = $path.Substring(0, $path.LastIndexOf('\')) }
  $path
}

# --- the user folders: Windows reads desktop.ini in a folder that is marked as read-only or system ---

function Get-Ini($folder) { Join-Path $folder 'desktop.ini' }

function Read-Folder($folder) {
  $ini = Get-Ini $folder
  @{ attributes = [int][IO.File]::GetAttributes($folder); ini = if (Test-Path -LiteralPath $ini) { [Convert]::ToBase64String([IO.File]::ReadAllBytes($ini)) } else { $null }
    marks = if (Test-Path -LiteralPath $ini) { [int][IO.File]::GetAttributes($ini) } else { 0 } }
}

function Write-Ini($folder, $bytes, $marks) {
  $ini = Get-Ini $folder; $new = "$ini.new"
  if (Test-Path -LiteralPath $ini) { [IO.File]::SetAttributes($ini, 'Normal') }
  [IO.File]::WriteAllBytes($new, $bytes)
  if (Test-Path -LiteralPath $ini) { [IO.File]::Replace($new, $ini, [NullString]::Value) } else { [IO.File]::Move($new, $ini) }
  [IO.File]::SetAttributes($ini, [IO.FileAttributes]$marks)
}

function Set-FolderIcon($folder, $file) {
  # Its other lines stay as they are: Windows keeps the name of the folder in the language of the person there.
  $ini = Get-Ini $folder; $lines = @(); $in = $false; $done = $false
  $old = if (Test-Path -LiteralPath $ini) { [IO.File]::ReadAllLines($ini, [Text.Encoding]::Default) } else { @() }
  foreach ($line in $old) {
    if ($line -match '^\s*\[') { $in = $line -match '^\s*\[\.ShellClassInfo\]\s*$'; $lines += $line; if ($in -and !$done) { $lines += "IconResource=$file,0"; $done = $true }; continue }
    if ($in -and $line -match '^\s*Icon(Resource|File|Index)\s*=') { continue }
    $lines += $line
  }
  if (!$done) { $lines = @('[.ShellClassInfo]', "IconResource=$file,0") + $lines }
  Write-Ini $folder ([Text.Encoding]::Unicode.GetPreamble() + [Text.Encoding]::Unicode.GetBytes(($lines -join "`r`n") + "`r`n")) ([int][IO.FileAttributes]'Hidden, System')
  [IO.File]::SetAttributes($folder, [IO.File]::GetAttributes($folder) -bor [IO.FileAttributes]::ReadOnly)
}

# --- what was there before ---

function Read-Record {
  if (!(Test-Path -LiteralPath $Record)) { return $null }
  try { $said = [IO.File]::ReadAllText($Record) | ConvertFrom-Json; [void]$said.values; [void]$said.folders; $said } catch { throw "$Record should say which icons you had, and it cannot be read. Nothing was changed." }
}

function Save-Record($said) {
  # Whole and read back before anything changes.
  $text = ConvertTo-Json $said -Depth 5
  [IO.File]::WriteAllText("$Record.new", $text)
  if ([IO.File]::ReadAllText("$Record.new") -cne $text) { throw 'What you have now could not be noted. Nothing was changed.' }
  if (Test-Path -LiteralPath $Record) { [IO.File]::Replace("$Record.new", $Record, [NullString]::Value) } else { [IO.File]::Move("$Record.new", $Record) }
}

function Update-Icons {
  if ($Branch -ne 'Software') { return }
  if (!('ImpossibleIcons.Native' -as [type])) { Add-Type -Namespace ImpossibleIcons -Name Native -MemberDefinition '[DllImport("shell32.dll")] public static extern void SHChangeNotify(int what, uint how, IntPtr one, IntPtr two);' }
  [ImpossibleIcons.Native]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero)     # Explorer reads the icons again
}

# --- the two ways ---

function Install-Icons {
  $places = @(Get-Places); $user = @(Get-Folders)
  $from = Join-Path $PSScriptRoot 'ico'; $to = Join-Path $Root 'ico'
  $needed = @(@($places) + @($user) | ForEach-Object { $_.icon } | Sort-Object -Unique)
  foreach ($icon in $needed) { if (!(Test-Path -LiteralPath (Join-Path $from "$icon.ico"))) { throw "$icon.ico is missing. Extract the whole download first. Nothing was changed." } }
  if ($List) { foreach ($one in $places) { "HKEY_CURRENT_USER\$($one.path) [$($one.name)]: $($one.icon)" }; foreach ($one in $user) { "$($one.path): $($one.icon)" }; return }
  $held = Read-Record
  [void][IO.Directory]::CreateDirectory($to)
  foreach ($icon in $needed) { [IO.File]::WriteAllBytes((Join-Path $to "$icon.ico"), [IO.File]::ReadAllBytes((Join-Path $from "$icon.ico"))) }

  # What is there now is noted, less what is ours already: of that the note from before counts. So a second installation, and one
  # after a run that was cut off, still know what was there first.
  $values = @(if ($held) { $held.values }); $noted = @(if ($held) { $held.folders })
  foreach ($one in $places) {
    $was = Read-Value $one.path $one.name
    $old = @($values | Where-Object { $_.path -eq $one.path -and $_.name -eq $one.name })
    if ($old -and $was -and (Test-Ours $was.value)) { continue }
    $until = if ($old) { $old[0].until } else { Get-Standing $one.path }
    $values = @($values | Where-Object { $_.path -ne $one.path -or $_.name -ne $one.name }) + [pscustomobject]@{ path = $one.path; name = $one.name; until = $until; kind = if ($was) { $was.kind } else { '' }; value = if ($was) { $was.value } else { '' } }
  }
  foreach ($one in $user) {
    $ini = Get-Ini $one.path
    if (@($noted | Where-Object { $_.path -eq $one.path }) -and (Test-Path -LiteralPath $ini) -and (Test-Ours ([IO.File]::ReadAllText($ini)))) { continue }
    $was = Read-Folder $one.path
    $noted = @($noted | Where-Object { $_.path -ne $one.path }) + [pscustomobject]@{ path = $one.path; attributes = $was.attributes; ini = $was.ini; marks = $was.marks }
  }
  Save-Record @{ values = $values; folders = $noted }

  $left = @()
  foreach ($one in $places) { try { Write-Value $one.path $one.name @{ kind = 'String'; value = "$(Join-Path $to "$($one.icon).ico"),0" } } catch { $left += "$($one.icon): $($_.Exception.Message)" } }
  foreach ($one in $user) { try { Set-FolderIcon $one.path (Join-Path $to "$($one.icon).ico") } catch { $left += "$($one.path): $($_.Exception.Message)" } }
  Update-Icons
  "$($places.Count) icons of the desktop and the drives and $($user.Count) user folders are set, less $($left.Count)."
  if ($left) { $left; throw 'Some icons were not taken. Start this again, or -Remove to go back.' }
  'To go back, start Remove.cmd.'
}

function Test-Ours($text) { "$text".IndexOf("$Root\", [StringComparison]::OrdinalIgnoreCase) -ge 0 }

function Clear-Kept {
  if (Test-Path -LiteralPath "$Record.new") { [IO.File]::Delete("$Record.new") }
  $ico = Join-Path $Root 'ico'
  if (Test-Path -LiteralPath $ico) { foreach ($file in [IO.Directory]::GetFiles($ico, '*.ico')) { [IO.File]::Delete($file) } }
  foreach ($folder in $ico, $Root) { if ((Test-Path -LiteralPath $folder) -and !@(Get-ChildItem -LiteralPath $folder -Force)) { [IO.Directory]::Delete($folder) } }
}

function Remove-Icons {
  $held = Read-Record
  if (!$held) { Clear-Kept; 'The icons are not installed. Nothing was changed.'; return }
  $left = @()
  foreach ($was in @($held.values)) {
    try {
      $now = Read-Value $was.path $was.name
      if ($now -and !(Test-Ours $now.value)) { continue }     # an icon that was chosen since then stays
      if ($was.kind) { Write-Value $was.path $was.name @{ kind = $was.kind; value = $was.value } } else { Remove-Value $was.path $was.name $was.until }
    } catch { $left += "$($was.path): $($_.Exception.Message)" }
  }
  foreach ($was in @($held.folders)) {
    try {
      if (!(Test-Path -LiteralPath $was.path)) { continue }
      $ini = Get-Ini $was.path
      if ((Test-Path -LiteralPath $ini) -and (Test-Ours ([IO.File]::ReadAllText($ini)))) {
        if ($was.ini) { Write-Ini $was.path ([Convert]::FromBase64String($was.ini)) $was.marks } else { [IO.File]::SetAttributes($ini, 'Normal'); [IO.File]::Delete($ini) }
        [IO.File]::SetAttributes($was.path, [IO.FileAttributes]$was.attributes)
      }
    } catch { $left += "$($was.path): $($_.Exception.Message)" }
  }
  Update-Icons
  if ($left) { $left; throw 'Not everything could be brought back. Start this again when that is repaired: what you had is still noted.' }
  [IO.File]::Delete($Record); Clear-Kept
  'The icons that you had are back.'
}

$code = 0
try { if ($Remove) { Remove-Icons } else { Install-Icons } } catch { Write-Host "$($_.Exception.Message)" -ForegroundColor Red; $code = 1 }
if ($Wait -and ![Console]::IsInputRedirected) { Write-Host 'Press a key to close this window.'; [void][Console]::ReadKey($true) }
exit $code
