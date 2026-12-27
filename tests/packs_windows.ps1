# The pack for Windows, installed and removed by Windows PowerShell: packs_windows.ps1 -Pack <folder with the archive opened>.
# It writes into a branch of the registry and folders of its own, so whoever runs it keeps the icons they have.
param([Parameter(Mandatory)][string]$Pack)
$ErrorActionPreference = 'Stop'
$work = Join-Path ([IO.Path]::GetTempPath()) "impossible-icons-$([Guid]::NewGuid().ToString('N'))"
$branch = "Software\ImpossibleIconsTest-$PID"; $folders = Join-Path $work 'folders'; $keep = Join-Path $work 'keep'
$computer = "HKCU:\$branch\Microsoft\Windows\CurrentVersion\Explorer\CLSID\{20D04FE0-3AEA-1069-A2D8-08002B30309D}\DefaultIcon"

function Get-All {
  $said = @()
  foreach ($key in @(Get-Item "HKCU:\$branch") + @(Get-ChildItem "HKCU:\$branch" -Recurse)) {
    $said += $key.Name
    foreach ($name in $key.GetValueNames()) { $said += "  $name=$($key.GetValueKind($name)):$($key.GetValue($name, $null, 'DoNotExpandEnvironmentNames'))" }
  }
  foreach ($one in Get-ChildItem $folders -Recurse -Force | Sort-Object FullName) {
    $said += "$($one.FullName) $([int]$one.Attributes) $(if (!$one.PSIsContainer) { [Convert]::ToBase64String([IO.File]::ReadAllBytes($one.FullName)) })"
  }
  $said -join "`n"
}
function Start-It([int]$code, [string[]]$more = @(), [string]$documents = '') {
  if ($documents) { $more = @($more | Where-Object { $_ }) + @('-Documents', $documents) }
  $said = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $script:from 'windows.ps1') -Branch $branch -Folders $folders -Keep $keep @more | Out-String
  if ($LASTEXITCODE -ne $code) { throw "exit $LASTEXITCODE and not ${code}: $said" }
  $said
}
function Confirm-That($true_, $what) { if (!$true_) { throw "NOT: $what" }; "ok  $what" }

try {
  $script:from = Join-Path $work 'pack'; Copy-Item -Recurse $Pack $from
  foreach ($name in 'Desktop', 'Documents', 'Music', 'Pictures') { [void](New-Item -ItemType Directory -Force (Join-Path $folders $name)) }
  $ini = Join-Path $folders 'Documents\desktop.ini'
  [IO.File]::WriteAllText($ini, "[.ShellClassInfo]`r`nLocalizedResourceName=@shell32.dll,-21770`r`nIconResource=C:\my.ico,3`r`n[Other]`r`nA=$([char]0xE9)`r`n", [Text.Encoding]::Unicode)
  (Get-Item $ini).Attributes = 'Hidden, System'; (Get-Item (Split-Path $ini)).Attributes = 'ReadOnly, Directory'
  [void](New-Item $computer -Force); Set-ItemProperty $computer '(default)' '%SystemRoot%\mine.ico,1' -Type ExpandString
  $before = Get-All

  $said = Start-It 0 '-List'; Confirm-That ((Get-All) -ceq $before) '-List changes nothing'
  foreach ($line in 'This PC gets computer.ico', 'Documents gets folder_documents.ico', "Drive $($env:SystemDrive) gets drive_system.ico") { Confirm-That ($said.Contains($line)) "-List says $line" }
  $said = Start-It 0; $after = Get-All; Confirm-That ($said -match '(\d+) of \1 icons of the desktop' -and $said -match 'set: This PC; ' -and $said -match '(\d+) of \1 folders have theirs: .*Music') 'it says what was set'
  foreach ($line in $after -split "`n" | Where-Object { $_ -match '=String:(.*),0$' }) { [void]($line -match '=String:(.*),0$'); if (!(Test-Path $Matches[1])) { throw "NOT: $($Matches[1]) is there" } }
  foreach ($name in 'computer', 'recycle_bin_empty', 'recycle_bin_full', 'network', 'user_folder', 'control_panel', 'drive_system', 'folder_desktop', 'folder_documents', 'folder_downloads', 'folder_music', 'folder_pictures', 'folder_videos') { Confirm-That ($after.Contains("\$name.ico,0")) "$name is set" }
  $said = [IO.File]::ReadAllText($ini)
  Confirm-That ($said.Contains('folder_documents.ico,0') -and $said.Contains('LocalizedResourceName=@shell32.dll,-21770') -and $said.Contains([string][char]0xE9) -and !$said.Contains('my.ico')) 'a folder gets the icon and keeps its other lines'
  Add-Type -AssemblyName System.Drawing
  $icon = New-Object Drawing.Icon (Join-Path $keep 'ico\computer.ico'), 32, 32; Confirm-That ($icon.Width -eq 32) 'Windows reads the icon at 32 pixels'; $icon.Dispose()
  [void](Start-It 0); Confirm-That ((Get-All) -ceq $after) 'a second installation changes nothing'
  [void](Start-It 0 '-Remove'); Confirm-That ((Get-All) -ceq $before) 'the way back is exact, also after two installations'
  Confirm-That (!(Test-Path $keep)) 'nothing is left'
  Confirm-That ((Start-It 0 '-Remove').Contains('not installed')) 'a removal without an installation says so'

  # a run that is cut off: what was there is noted, and some of it is changed already
  [void](Start-It 0); Set-ItemProperty $computer '(default)' '%SystemRoot%\mine.ico,1' -Type ExpandString
  [void](Start-It 0); [void](Start-It 0 '-Remove'); Confirm-That ((Get-All) -ceq $before) 'a run that was cut off is gone on with, and the way back is exact'

  # a folder that refuses: the rest is set, it is said, and the way back stays open
  $held = [IO.File]::Open($ini, 'Open', 'Read', 'None')
  try { $refused = Start-It 1 } finally { $held.Close() }
  Confirm-That (!(Test-Path (Join-Path $keep 'before.json'))) 'what cannot be noted is not changed'
  Confirm-That ((Get-All) -ceq $before) 'and nothing else is'
  [void](Start-It 0); $held = [IO.File]::Open($ini, 'Open', 'Read', 'None')
  try { [void](Start-It 1 '-Remove') } finally { $held.Close() }
  Confirm-That (Test-Path (Join-Path $keep 'before.json')) 'a removal that is refused keeps the note'
  [void](Start-It 0 '-Remove'); Confirm-That ((Get-All) -ceq $before) 'and the next one ends it'

  # a folder that can be read and not written: its file keeps its marks, and the way back is exact
  $block = New-Item -ItemType Directory "$ini.new"; [void](Start-It 1); $block.Delete()
  Confirm-That ([int](Get-Item $ini -Force).Attributes -eq 6) 'a file that cannot be written keeps its marks'
  [void](Start-It 0 '-Remove'); Confirm-That ((Get-All) -ceq $before) 'and nothing of the folder is lost'
  $held = [IO.File]::Open($ini, 'Open', 'Read', 'Read')
  try { [void](Start-It 1) } finally { $held.Close() }
  Confirm-That ([int](Get-Item $ini -Force).Attributes -eq 6) 'nor when it cannot be replaced'
  [void](Start-It 0 '-Remove'); Confirm-That ((Get-All) -ceq $before) 'and the way back is exact again'

  # two runs at the same moment: the second one says so and changes nothing
  $first = New-Object Threading.Mutex($true, "Local\ImpossibleIcons-$($branch -replace '\W', '-')")
  try { $said = Start-It 1; $two = Start-It 1 '-Remove' } finally { $first.ReleaseMutex(); $first.Close() }
  Confirm-That ($said.Contains('runs now') -and $two.Contains('runs now') -and (Get-All) -ceq $before) 'a second run at the same moment changes nothing'

  # what may not be looked at is not what is not there: the note, the file of a folder, the folder itself and a value of the registry
  $docs = Split-Path $ini
  foreach ($shut in $keep, $ini, $docs) {
    [void](Start-It 0); $rule = if (Test-Path -LiteralPath $shut -PathType Leaf) { '*S-1-1-0:(RX)' } else { '*S-1-1-0:(OI)(CI)(RX)' }
    $after = Get-All; [void](icacls.exe $shut /deny $rule)
    try { $said = Start-It 1 '-Remove'; $two = Start-It 1 } finally { [void](icacls.exe $shut /remove:d '*S-1-1-0') }
    Confirm-That (Test-Path (Join-Path $keep 'before.json')) "$(Split-Path $shut -Leaf) that may not be looked at keeps the note"
    if ($shut -eq $keep) { Confirm-That ((Get-All) -ceq $after -and !$said.Contains('not installed')) 'and nothing is changed' } else { Confirm-That ($said.Contains($docs)) 'and is named' }
    [void](Start-It 0 '-Remove'); Confirm-That ((Get-All) -ceq $before) 'and the way back is exact when it may be'
  }
  [void](Start-It 0); $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey($computer.Substring(6), 'ReadWriteSubTree', 'ChangePermissions, ReadKey'); $rights = $key.GetAccessControl()
  $rule = New-Object Security.AccessControl.RegistryAccessRule((New-Object Security.Principal.SecurityIdentifier 'S-1-1-0'), 'QueryValues', 'Deny'); $rights.AddAccessRule($rule); $key.SetAccessControl($rights)
  try { [void](Start-It 1 '-Remove') } finally { [void]$rights.RemoveAccessRule($rule); $key.SetAccessControl($rights); $key.Close() }
  Confirm-That (Test-Path (Join-Path $keep 'before.json')) 'a value that may not be read keeps the note'
  [void](Start-It 0 '-Remove'); Confirm-That ((Get-All) -ceq $before) 'and the way back is exact when it may be'

  # what is not ours stays: a file beside the icons, and a line that another program wrote into a folder since then
  [void](Start-It 0); $mine = Join-Path $keep 'ico\mine.ico'; [IO.File]::WriteAllText($mine, 'mine')
  $music = Join-Path $folders 'Music\desktop.ini'
  foreach ($file in $ini, $music) { (Get-Item $file -Force).Attributes = 'Normal'; [IO.File]::AppendAllText($file, "[Later]`r`nB=1`r`n", [Text.Encoding]::Unicode) }
  [void](Start-It 0 '-Remove'); $said = [IO.File]::ReadAllText($ini)
  Confirm-That ($said.Contains('B=1') -and $said.Contains('IconResource=C:\my.ico,3') -and !$said.Contains('folder_documents')) 'a line that was written since then stays, and the icon of before is back'
  Confirm-That ([IO.File]::ReadAllText($music).Contains('B=1') -and ![IO.File]::ReadAllText($music).Contains('folder_music')) 'also where there was no file before'
  Confirm-That ([IO.File]::ReadAllText($mine) -ceq 'mine') 'a file of somebody else beside the icons stays'
  [void](Start-It 0 '-Remove'); Confirm-That (Test-Path $mine) 'also when nothing is installed'
  Remove-Item (Split-Path (Split-Path $mine)) -Recurse; $before = Get-All

  # a folder that the person moved since then, once or twice, back again or to where another one stood, with and without another
  # installation at each place: every folder gets back what it had itself. A folder is moved as Windows does it, with what is in it.
  $places = 'Documents', 'Second', 'Third' | ForEach-Object { Join-Path $folders $_ }; $docs = $places[0]
  function Move-It($from, $to) { [IO.Directory]::Move($from, $to) }
  function New-Own($at, $icon) { [void](New-Item -ItemType Directory -Force $at); $file = Join-Path $at 'desktop.ini'; [IO.File]::WriteAllText($file, "[.ShellClassInfo]`r`nIconResource=C:\$icon.ico,7`r`n", [Text.Encoding]::Unicode); (Get-Item $file).Attributes = 'Hidden, System'; (Get-Item $at).Attributes = 'ReadOnly, Directory' }
  function Get-Own($at) { "$([int](Get-Item $at -Force).Attributes) $([int](Get-Item (Join-Path $at 'desktop.ini') -Force).Attributes) $([Convert]::ToBase64String([IO.File]::ReadAllBytes((Join-Path $at 'desktop.ini'))))" }
  $first = Get-Own $docs
  foreach ($again in $false, $true) {
    $how = if ($again) { ', installed again at each place' } else { '' }
    # once: Documents is another place now, and the first one is gone
    [void](Start-It 0); Move-It $docs $places[1]; if ($again) { [void](Start-It 0 '' $places[1]) }
    [void](Start-It 0 '-Remove' $places[1]); Confirm-That ((Get-Own $places[1]) -ceq $first) "a folder that was moved gets back what it had$how"
    Move-It $places[1] $docs; Confirm-That ((Get-All) -ceq $before) 'and nothing else is changed'
    # two folders of one kind: the second has an icon of its own, is installed at its place, and is moved to a third
    [void](Start-It 0); New-Own $places[1] 'second'; $second = Get-Own $places[1]
    [void](Start-It 0 '' $places[1]); Move-It $places[1] $places[2]; if ($again) { [void](Start-It 0 '' $places[2]) }
    [void](Start-It 0 '-Remove' $places[2]); Confirm-That ((Get-Own $places[2]) -ceq $second) "a second folder that moved on gets back its own$how"
    Confirm-That ((Get-Own $docs) -ceq $first) 'and the first one its own'
    # and the second comes back to the very place where the first one stood
    [void](Start-It 0); New-Own $places[1] 'second'; [void](Start-It 0 '' $places[1]); Move-It $docs (Join-Path $folders 'Away'); Move-It $places[1] $docs; if ($again) { [void](Start-It 0) }
    Move-It (Join-Path $folders 'Away') $places[1]; [void](Start-It 0 '-Remove' $places[1])
    Confirm-That ((Get-Own $docs) -ceq $second) "a folder that took the place of another gets back its own$how"
    Confirm-That ((Get-Own $places[1]) -ceq $first) 'and that other one its own'
    foreach ($gone in $docs, $places[2]) { Get-ChildItem $gone -Force | ForEach-Object { $_.Attributes = 'Normal' }; (Get-Item $gone -Force).Attributes = 'Directory'; Remove-Item $gone -Recurse -Force }
    Move-It $places[1] $docs; Confirm-That ((Get-All) -ceq $before) 'and nothing else is changed'
  }
  # what version 1.3.0 left has no number in its file and in its note
  [void](Start-It 0); $note = Join-Path $keep 'before.json'; $old = [IO.File]::ReadAllText($note) | ConvertFrom-Json; foreach ($one in $old.folders) { $one.PSObject.Properties.Remove('number') }; [IO.File]::WriteAllText($note, (ConvertTo-Json $old -Depth 5))
  foreach ($file in Get-ChildItem $folders -Recurse -Force -Filter desktop.ini) { $was = $file.Attributes; $file.Attributes = 'Normal'; [IO.File]::WriteAllText($file.FullName, ([IO.File]::ReadAllText($file.FullName) -replace 'ImpossibleIconsNote=\w+\r\n', ''), [Text.Encoding]::Unicode); $file.Attributes = $was }
  [void](Start-It 0 '-Remove'); Confirm-That ((Get-All) -ceq $before) 'what version 1.3.0 left is brought back'

  # an update that is cut off while it writes: the icon that Explorer shows is never written to, it is replaced by a whole one
  [void](Start-It 0); $shown = Join-Path $keep 'ico\computer.ico'; $was = [Convert]::ToBase64String([IO.File]::ReadAllBytes($shown))
  $right = [IO.File]::ReadAllBytes((Join-Path $from 'ico\computer.ico')); [IO.File]::WriteAllBytes((Join-Path $from 'ico\computer.ico'), [IO.File]::ReadAllBytes((Join-Path $from 'ico\network.ico')))
  $held = [IO.File]::Open($shown, 'Open', 'Read', 'Read'); try { [void](Start-It 1) } finally { $held.Close() }
  Confirm-That ([Convert]::ToBase64String([IO.File]::ReadAllBytes($shown)) -ceq $was) 'an icon that cannot be replaced stays whole'
  $block = New-Item -ItemType Directory "$shown.new"; [void](Start-It 1); $block.Delete()
  Confirm-That ([Convert]::ToBase64String([IO.File]::ReadAllBytes($shown)) -ceq $was) 'nor is it touched when the new one cannot be written'
  $held = [IO.File]::Open($shown, 'Open', 'Read', 'ReadWrite, Delete')
  try { [void](Start-It 0); $copy = New-Object IO.MemoryStream; $held.CopyTo($copy); Confirm-That ([Convert]::ToBase64String($copy.ToArray()) -ceq $was) 'who reads the old one meanwhile gets all of it' } finally { $held.Close() }
  Confirm-That ([Convert]::ToBase64String([IO.File]::ReadAllBytes($shown)) -cne $was) 'and that run brings the new one'
  [IO.File]::WriteAllBytes((Join-Path $from 'ico\computer.ico'), $right); [void](Start-It 0 '-Remove'); Confirm-That (((Get-All) -ceq $before) -and !(Test-Path $keep)) 'and nothing of it is left'

  # a folder on a drive that is away: the note stays until it is back
  [void](Start-It 0); $note = Join-Path $keep 'before.json'; $said = [IO.File]::ReadAllText($note)
  $free = [char[]](90..68) | Where-Object { !(Test-Path "${_}:\") } | Select-Object -First 1
  $away = $said | ConvertFrom-Json; ($away.folders | Where-Object { $_.path -like '*Pictures' }).path = "${free}:\Pictures"; [IO.File]::WriteAllText($note, (ConvertTo-Json $away -Depth 5))
  Confirm-That ((Start-It 1 '-Remove').Contains("${free}:\Pictures")) 'a folder whose drive is away is named'
  Confirm-That ((Test-Path $note) -and (Test-Path (Join-Path $keep 'ico\folder_pictures.ico'))) 'and its note and its icon stay'
  [IO.File]::WriteAllText($note, $said); [void](Start-It 0 '-Remove'); Confirm-That ((Get-All) -ceq $before) 'and the way back is exact when it is there again'

  [void](Start-It 0); Set-ItemProperty $computer '(default)' 'C:\later.ico'
  [void](Start-It 0 '-Remove'); Confirm-That ((Get-ItemProperty $computer).'(default)' -ceq 'C:\later.ico') 'an icon that was chosen since then stays'
  Remove-Item (Join-Path $from 'ico\computer.ico'); $before = Get-All
  [void](Start-It 1); Confirm-That ((Get-All) -ceq $before) 'a download that is not whole changes nothing'
  'the pack for Windows: all right'
} finally {
  if (Test-Path "HKCU:\$branch") { Remove-Item "HKCU:\$branch" -Recurse }
  Get-ChildItem $work -Recurse -Force | ForEach-Object { $_.Attributes = 'Normal' }
  Remove-Item $work -Recurse -Force
}
