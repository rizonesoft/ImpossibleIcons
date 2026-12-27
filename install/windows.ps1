# Gives the desktop, the drives and the user folders the icons of Impossible Icons, for the person who is signed in alone, and
# takes them back. It needs no administrator. Install.cmd and Remove.cmd start it; by hand:
#   powershell -ExecutionPolicy Bypass -File windows.ps1            sets the icons
#   powershell -ExecutionPolicy Bypass -File windows.ps1 -Remove    brings back exactly what was there
# -List says what would change and changes nothing. -Branch and -Folders are for the tests: another branch of the registry of this
# person, and a folder that holds the user folders, of which -Documents may be elsewhere; -Keep is where the icons then stay.
param([switch]$Remove, [switch]$List, [switch]$Wait, [string]$Branch = 'Software', [string]$Folders = '', [string]$Documents = '', [string]$Keep = '')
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
  # Explorer shows a user folder with the icon of its class; desktop.ini is for programs that ask by its path. Windows says which
  # class it is, and has a second one for the same folder under This PC.
  foreach ($row in @(@('folder_desktop', '{754AC886-DF64-4CBA-86B5-F7FBF4FBCEF5}'),
      @('folder_documents', '{FDD39AD0-238F-46AF-ADB4-6C85480369C7}', '{F42EE2D3-909F-4907-8871-4C22FC0BF756}'), @('folder_downloads', '{374DE290-123F-4565-9164-39C4925E467B}', '{7D83EE9B-2244-4E70-B1F5-5393042AF1E4}'),
      @('folder_music', '{4BD8D571-6D19-48D3-BE97-422220080E43}', '{A0C69A99-21C8-4671-8703-7934162FCF1D}'), @('folder_pictures', '{33E28130-4E1E-4676-835A-98395C3BC3BB}', '{0DDD015D-B06C-45D5-8C4C-F59713854639}'),
      @('folder_videos', '{18989B1D-99B5-455B-841C-AB7C74E4DDFC}', '{35286A68-3C57-41A1-BBB1-0EAE73D76C95}'))) {
    $kinds = @(foreach ($id in $row | Select-Object -Skip 1) {
      $key = [Microsoft.Win32.Registry]::LocalMachine.OpenSubKey("SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\FolderDescriptions\$id")
      if ($key) { try { if ("$($key.GetValue('ParsingName', ''))" -match '(\{[0-9A-Fa-f-]{36}\})\s*$') { $Matches[1].ToUpperInvariant() } } finally { $key.Close() } }
    })
    foreach ($class in $kinds | Sort-Object -Unique) { @{ path = "$Classes\$class\DefaultIcon"; name = ''; icon = $row[0] } }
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
        @('My Music', 'Music', 'folder_music'), @('My Pictures', 'Pictures', 'folder_pictures'), @('My Video', 'Videos', 'folder_videos'))) {
      $path = if ($Documents -and $row[1] -eq 'Documents') { $Documents } elseif ($Folders) { Join-Path $Folders $row[1] } else { [Environment]::ExpandEnvironmentVariables("$($said.GetValue($row[0], ''))") }
      if ($path -and (Test-Folder $path)) { @{ path = $path; icon = $row[2] } }
    }
  } finally { if ($said) { $said.Close() } }
}

# --- the registry ---

function Test-There($path) {
  # Test-Path says no to what may not be looked at, too. Only the system's own "not found" is a no here, and anything else is thrown.
  try { [void][IO.File]::GetAttributes($path); $true } catch [IO.FileNotFoundException], [IO.DirectoryNotFoundException] { $false }
}

function Test-Folder($path) { (Test-There $path) -and ([IO.File]::GetAttributes($path) -band [IO.FileAttributes]::Directory) }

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
  @{ attributes = [int][IO.File]::GetAttributes($folder); ini = if (Test-There $ini) { [Convert]::ToBase64String([IO.File]::ReadAllBytes($ini)) } else { $null }
    marks = if (Test-There $ini) { [int][IO.File]::GetAttributes($ini) } else { 0 } }
}

function Write-Ini($folder, $bytes, $marks) {
  # The new file is whole before the old one is touched, and an old one that cannot be replaced gets its marks back.
  $ini = Get-Ini $folder; $new = "$ini.new"
  [IO.File]::WriteAllBytes($new, $bytes)
  try {
    if (Test-There $ini) {
      $had = [IO.File]::GetAttributes($ini)
      try { [IO.File]::SetAttributes($ini, 'Normal'); [IO.File]::Replace($new, $ini, [NullString]::Value) } catch { [IO.File]::SetAttributes($ini, $had); throw }
    } else { [IO.File]::Move($new, $ini) }
  } finally { if (Test-Path -LiteralPath $new -PathType Leaf) { [IO.File]::Delete($new) } }
  [IO.File]::SetAttributes($ini, [IO.FileAttributes]$marks)
}

function Split-Ini([byte[]]$bytes) {
  # The lines that name the icon of the folder, and all lines with a mark where the icon belongs.
  $icon = @(); $lines = @(); $in = $false; $done = $false
  $reader = New-Object IO.StreamReader((New-Object IO.MemoryStream(, $bytes)), [Text.Encoding]::Default, $true)
  while ($null -ne ($line = $reader.ReadLine())) {
    if ($line -match '^\s*\[') { $in = $line -match '^\s*\[\.ShellClassInfo\]\s*$'; $lines += $line; if ($in -and !$done) { $lines += $null; $done = $true }; continue }
    if ($in -and $line -match '^\s*(Icon(Resource|File|Index)|ImpossibleIconsNote)\s*=') { $icon += $line } else { $lines += $line }
  }
  if (!$done) { $lines = @('[.ShellClassInfo]', $null) + $lines }
  @{ icon = $icon; lines = $lines }
}

function Join-Ini($parts, $icon) {
  # Its other lines stay as they are: Windows keeps the name of the folder in the language of the person there.
  $lines = @(foreach ($line in $parts.lines) { if ($null -eq $line) { $icon } else { $line } })
  , [byte[]]([Text.Encoding]::Unicode.GetPreamble() + [Text.Encoding]::Unicode.GetBytes(($lines -join "`r`n") + "`r`n"))
}

function Get-Bytes($folder) { $ini = Get-Ini $folder; if (Test-There $ini) { , [IO.File]::ReadAllBytes($ini) } else { , [byte[]]@() } }

function Get-OurLine($folder) { $icon = @((Split-Ini (Get-Bytes $folder)).icon); if ($icon | Where-Object { Test-Ours $_ }) { $icon } }     # with the number beside it

function Set-FolderIcon($folder, $file, $number) {
  Write-Ini $folder (Join-Ini (Split-Ini (Get-Bytes $folder)) @("IconResource=$file,0", "ImpossibleIconsNote=$number")) ([int][IO.FileAttributes]'Hidden, System')
  [IO.File]::SetAttributes($folder, [IO.File]::GetAttributes($folder) -bor [IO.FileAttributes]::ReadOnly)
}

function Get-Note($noted, $path) {
  # What the folder at PATH had before our icon. The number that stands beside our icon in its file names the note, so the note goes
  # with the folder wherever it is moved. A file of version 1.3.0 has no number: then the note of this place counts, or the newest of this kind.
  $parts = Split-Ini (Get-Bytes $path); $number = Get-Number $parts
  $found = if ($number) { @($noted | Where-Object { $_.number -eq $number }) } else { @($noted | Where-Object { !$_.number -and $_.path -eq $path }) }
  if (!$found -and !$number) { $kind = Get-Folders | Where-Object { $_.path -eq $path } | ForEach-Object { $_.icon }; $found = @($noted | Where-Object { !$_.number -and $kind -and $_.icon -eq $kind }) }
  if ($found) { $note = $found[-1].PSObject.Copy() }
  else {     # nobody knows any more what was there: only our own lines go
    $note = [pscustomobject]@{ icon = ''; attributes = [int][IO.File]::GetAttributes($path); marks = [int][IO.File]::GetAttributes((Get-Ini $path)); ini = [Convert]::ToBase64String((Join-Ini $parts @())) }
  }
  $note | Add-Member path $path -Force; $note | Add-Member number $number -Force
  $note
}

function Get-Number($parts) { foreach ($line in $parts.icon) { if ($line -match '^\s*ImpossibleIconsNote\s*=\s*(\w+)') { return $Matches[1] } } }

function Restore-Folder($was) {
  $folder = $was.path; $ini = Get-Ini $folder; $now = Get-Bytes $folder
  [byte[]]$before = @(); if ($was.ini) { $before = [Convert]::FromBase64String($was.ini) }
  $ours = Get-OurLine $folder
  if (!$ours) {     # an icon that was chosen since then stays; a run that was cut off may have taken the marks alone
    if ($was.ini -and [Convert]::ToBase64String($now) -ceq $was.ini -and [IO.File]::GetAttributes($ini) -eq 'Normal') { [IO.File]::SetAttributes($ini, [IO.FileAttributes]$was.marks) }
    return
  }
  $noted = Split-Ini $before
  if ([Convert]::ToBase64String((Join-Ini $noted $ours)) -ceq [Convert]::ToBase64String($now)) {     # nobody else wrote there
    if ($was.ini) { Write-Ini $folder $before $was.marks } else { [IO.File]::SetAttributes($ini, 'Normal'); [IO.File]::Delete($ini) }
    if (!($was.attributes -band [int][IO.FileAttributes]::ReadOnly)) { [IO.File]::SetAttributes($folder, [IO.File]::GetAttributes($folder) -band -bnot [int][IO.FileAttributes]::ReadOnly) }
  } else { Write-Ini $folder (Join-Ini (Split-Ini $now) $noted.icon) ([int][IO.File]::GetAttributes($ini)) }     # what was written there since then stays, and Windows reads it in a folder with this mark
}

# --- what was there before ---

function Read-Record {
  if (!(Test-There $Record)) { return $null }
  try { $said = [IO.File]::ReadAllText($Record) | ConvertFrom-Json; [void]$said.values; [void]$said.folders; [void]$said.icons; foreach ($one in $said.folders) { if (!$one.PSObject.Properties['number']) { $one | Add-Member number '' } }; $said } catch { throw "$Record should say which icons you had, and it cannot be read. Nothing was changed." }
}

function Save-Record($said) {
  # Whole and read back before anything changes.
  $text = ConvertTo-Json $said -Depth 5
  [IO.File]::WriteAllText("$Record.new", $text)
  if ([IO.File]::ReadAllText("$Record.new") -cne $text) { throw 'What you have now could not be noted. Nothing was changed.' }
  if (Test-There $Record) { [IO.File]::Replace("$Record.new", $Record, [NullString]::Value) } else { [IO.File]::Move("$Record.new", $Record) }
}

function Update-Icons {
  if ($Branch -ne 'Software') { return }
  if (!('ImpossibleIcons.Native' -as [type])) { Add-Type -Namespace ImpossibleIcons -Name Native -MemberDefinition '[DllImport("shell32.dll")] public static extern void SHChangeNotify(int what, uint how, IntPtr one, IntPtr two);' }
  [ImpossibleIcons.Native]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero)     # Explorer reads the icons again
}

# --- the two ways ---

function Get-Title($one) {
  $titles = @{ computer = 'This PC'; recycle_bin_empty = 'Recycle Bin, empty'; recycle_bin_full = 'Recycle Bin, full'; network = 'Network'; user_folder = 'Your own folder'; control_panel = 'Control Panel' }
  if ($titles[$one.icon]) { $titles[$one.icon] } elseif ($one.path -match 'Drives\\(.)\\') { "Drive $($Matches[1]):" } else { (Get-Culture).TextInfo.ToTitleCase($one.icon.Replace('folder_', '')) }
}

function Install-Icons {
  $places = @(Get-Places); $user = @(Get-Folders)
  $from = Join-Path $PSScriptRoot 'ico'; $to = Join-Path $Root 'ico'
  $needed = @(@($places) + @($user) | ForEach-Object { $_.icon } | Sort-Object -Unique)
  foreach ($icon in $needed) { if (!(Test-There (Join-Path $from "$icon.ico"))) { throw "$icon.ico is missing. Extract the whole download first. Nothing was changed." } }
  if ($List) {
    foreach ($one in $places) { "$(Get-Title $one) gets $($one.icon).ico   (HKEY_CURRENT_USER\$($one.path) [$($one.name)])" }
    foreach ($one in $user) { "The folder $($one.path) gets $($one.icon).ico   (desktop.ini)" }
    return
  }
  $held = Read-Record
  [void][IO.Directory]::CreateDirectory($to)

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
  $numbers = @{}
  foreach ($one in $user) {
    if (Get-OurLine $one.path) {     # ours already, here or where it stood before
      $was = Get-Note $noted $one.path; $was | Add-Member icon $one.icon -Force
      if (!$was.number) { $was.number = [Guid]::NewGuid().ToString('N'); $noted = @($noted | Where-Object { $_.path -ne $one.path -or $_.number }) }
      $noted = @($noted | Where-Object { $_.path -ne $one.path -or $_.number -ne $was.number }) + $was
    } else {
      $now = Read-Folder $one.path
      $was = [pscustomobject]@{ path = $one.path; icon = $one.icon; number = [Guid]::NewGuid().ToString('N'); attributes = $now.attributes; ini = $now.ini; marks = $now.marks }
      $noted = @($noted | Where-Object { $_.path -ne $one.path -or ($_.number -and $_.ini -cne $was.ini) }) + $was     # an older one may be of a folder that stood here and was moved
    }
    $numbers[$one.path] = $was.number
  }
  Save-Record @{ values = $values; folders = $noted; icons = @(@($needed) + @(if ($held) { $held.icons }) | Sort-Object -Unique) }
  foreach ($icon in $needed) { Write-Icon (Join-Path $to "$icon.ico") ([IO.File]::ReadAllBytes((Join-Path $from "$icon.ico"))) }

  $left = @(); $set = @(@(), @())
  foreach ($one in $places) { try { Write-Value $one.path $one.name @{ kind = 'String'; value = "$(Join-Path $to "$($one.icon).ico"),0" }; $set[0] += Get-Title $one } catch { $left += "$($one.icon): $($_.Exception.Message)" } }
  foreach ($one in $user) { try { Set-FolderIcon $one.path (Join-Path $to "$($one.icon).ico") $numbers[$one.path]; $set[1] += Split-Path $one.path -Leaf } catch { $left += "$($one.path): $($_.Exception.Message)" } }
  Update-Icons
  "$($set[0].Count) of $($places.Count) icons of the desktop and the drives are set$(if ($set[0]) { ": $(($set[0] | Select-Object -Unique) -join '; ')" })."
  "$($set[1].Count) of $($user.Count) folders have theirs$(if ($set[1]) { ": $($set[1] -join '; ')" })."
  "$($left.Count) were refused."
  if ($left) { $left; throw 'Some icons were not taken. Start this again, or -Remove to go back.' }
  'To go back, start Remove.cmd.'
}

function Write-Icon($file, $bytes) {
  # Whole beside its place first: Explorer may show the old one now.
  $new = "$file.new"
  try {
    [IO.File]::WriteAllBytes($new, $bytes)
    if (Test-There $file) { [IO.File]::Replace($new, $file, [NullString]::Value) } else { [IO.File]::Move($new, $file) }
  } finally { if (Test-Path -LiteralPath $new -PathType Leaf) { [IO.File]::Delete($new) } }
}

function Test-Ours($text) { "$text".IndexOf("$Root\", [StringComparison]::OrdinalIgnoreCase) -ge 0 }

function Clear-Kept($icons) {
  # The files that were put there, and the folders when nothing else is in them.
  $ico = Join-Path $Root 'ico'
  foreach ($file in @("$Record.new") + @($icons | ForEach-Object { Join-Path $ico "$_.ico"; Join-Path $ico "$_.ico.new" })) { if (Test-There $file) { [IO.File]::Delete($file) } }
  foreach ($folder in $ico, $Root) { if ((Test-There $folder) -and !@(Get-ChildItem -LiteralPath $folder -Force)) { [IO.Directory]::Delete($folder) } }
}

function Remove-Icons {
  $held = Read-Record
  if (!$held) { 'The icons are not installed. Nothing was changed.'; return }
  $left = @(); $user = @(Get-Folders)
  foreach ($was in @($held.values)) {
    try {
      $now = Read-Value $was.path $was.name
      if ($now -and !(Test-Ours $now.value)) { continue }     # an icon that was chosen since then stays
      if ($was.kind) { Write-Value $was.path $was.name @{ kind = $was.kind; value = $was.value } } else { Remove-Value $was.path $was.name $was.until }
    } catch { $left += "$($was.path): $($_.Exception.Message)" }
  }
  foreach ($path in @(@($held.folders | ForEach-Object { $_.path }) + @($user | ForEach-Object { $_.path }) | Select-Object -Unique)) {     # where they stood and where they are now
    try {
      if (Test-There $path) {
        if (Get-OurLine $path) { Restore-Folder (Get-Note $held.folders $path) }
        else { $held.folders | Where-Object { $_.path -eq $path } | Select-Object -Last 1 | ForEach-Object { Restore-Folder $_ } }
      } elseif (!(Test-There ([IO.Path]::GetPathRoot($path)))) { throw 'its drive is not connected now.' }     # a folder that was deleted needs nothing
    } catch { $left += "$($path): $($_.Exception.Message)" }
  }
  Update-Icons
  if ($left) { $left; throw 'Not everything could be brought back. Start this again when that is repaired: what you had is still noted.' }
  [IO.File]::Delete($Record); Clear-Kept $held.icons
  'The icons that you had are back.'
}

$code = 0
# One run at a time: a second one would note what the first is changing. Windows takes the lock back from a run that was cut off.
$alone = New-Object Threading.Mutex($false, "Local\ImpossibleIcons-$($Branch -replace '\W', '-')")
try { $mine = $alone.WaitOne(0) } catch [Threading.AbandonedMutexException] { $mine = $true }
try { if (!$mine) { throw 'Another installation or removal runs now. Nothing was changed.' }; if ($Remove) { Remove-Icons } else { Install-Icons } } catch { Write-Host "$($_.Exception.Message)" -ForegroundColor Red; $code = 1 } finally { if ($mine) { $alone.ReleaseMutex() } }
if ($Wait -and ![Console]::IsInputRedirected) { Write-Host 'Press a key to close this window.'; [void][Console]::ReadKey($true) }
exit $code
