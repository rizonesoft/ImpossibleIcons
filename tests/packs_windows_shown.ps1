# Does the shell of Windows show the icons after the installation, and those from before after the removal? It changes the icons
# of whoever runs it, so it runs only on a computer of GitHub that is thrown away: packs_windows_shown.ps1 -Pack <folder>.
param([Parameter(Mandatory)][string]$Pack, [string]$Ask = '')
$ErrorActionPreference = 'Stop'
if (!$env:GITHUB_ACTIONS) { throw 'This changes the icons of the person who runs it. It is for GitHub.' }
Add-Type -AssemblyName System.Drawing
$places = [ordered]@{ '::{20D04FE0-3AEA-1069-A2D8-08002B30309D}' = 'computer'; '::{645FF040-5081-101B-9F08-00AA002F954E}' = 'recycle_bin_empty recycle_bin_full'; "$env:SystemDrive\" = 'drive_system' }
$places["$env:USERPROFILE\Downloads"] = 'folder_downloads'
foreach ($row in @('MyDocuments', 'folder_documents'), @('MyMusic', 'folder_music'), @('MyPictures', 'folder_pictures'), @('MyVideos', 'folder_videos'), @('DesktopDirectory', 'folder_desktop')) { $places[[Environment]::GetFolderPath($row[0])] = $row[1] }

if ($Ask) {     # a new process each time, so nothing that a process keeps is asked
  Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Drawing; using System.Runtime.InteropServices;
public static class Shown {
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)] struct Info { public IntPtr icon; public int index; public uint attributes; [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)] public string name; [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 80)] public string type; }
  [DllImport("shell32.dll", CharSet = CharSet.Unicode)] static extern int SHParseDisplayName(string name, IntPtr context, out IntPtr list, uint asked, out uint got);
  [DllImport("shell32.dll", CharSet = CharSet.Unicode)] static extern IntPtr SHGetFileInfoW(IntPtr list, uint attributes, ref Info info, int size, uint flags);
  public static void Save(string name, string file) {
    IntPtr list; uint got; int code = SHParseDisplayName(name, IntPtr.Zero, out list, 0, out got); if (code != 0) Marshal.ThrowExceptionForHR(code);
    var info = new Info(); if (SHGetFileInfoW(list, 0, ref info, Marshal.SizeOf(info), 0x108) == IntPtr.Zero) throw new Exception("no icon for " + name);     // an icon, the large one, by its list
    using (var icon = Icon.FromHandle(info.icon)) using (var picture = icon.ToBitmap()) picture.Save(file);
  }
}
'@
  $n = 0; foreach ($place in $places.Keys) { [Shown]::Save($place, (Join-Path $Ask "$n.png")); $n++ }
  exit 0
}

function Get-Shown($name) {
  $to = Join-Path $env:RUNNER_TEMP $name; [void](New-Item -ItemType Directory -Force $to)
  & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $PSCommandPath -Pack $Pack -Ask $to
  if ($LASTEXITCODE) { throw 'the shell was not asked' }
  $to
}
function Get-Gap($one, $other) {     # the mean difference of two pictures with 32 pixels, on grey, of 255
  $sum = 0
  foreach ($y in 0..31) { foreach ($x in 0..31) { $a = $one.GetPixel($x, $y); $b = $other.GetPixel($x, $y)
    foreach ($part in 'R', 'G', 'B') { $sum += [Math]::Abs(($a.$part * $a.A - $b.$part * $b.A) / 255 + 128 * ($b.A - $a.A) / 255) } } }
  $sum / 3072
}
$first = Get-Shown 'first'
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Pack 'windows.ps1'); if ($LASTEXITCODE) { throw 'not installed' }
Rename-Item $Pack "$Pack-gone"     # the download may go
$with = Get-Shown 'with'
Rename-Item "$Pack-gone" $Pack
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Pack 'windows.ps1') -Remove; if ($LASTEXITCODE) { throw 'not removed' }
$last = Get-Shown 'last'
$n = 0; $bad = 0
foreach ($place in $places.Keys) {
  $was = [Drawing.Bitmap]::FromFile("$first\$n.png"); $is = [Drawing.Bitmap]::FromFile("$with\$n.png"); $after = [Drawing.Bitmap]::FromFile("$last\$n.png")
  $ours = ($places[$place].Split(' ') | ForEach-Object { Get-Gap ([Drawing.Bitmap]::FromFile((Resolve-Path "$PSScriptRoot\..\icons\color\32\$_.png").Path)) $is } | Measure-Object -Minimum).Minimum
  $row = "$place  " + "to ours {0:n1}, to what was there {1:n1}, after the removal {2:n1}" -f $ours, (Get-Gap $was $is), (Get-Gap $was $after)
  if ($ours -gt 3 -or (Get-Gap $was $is) -lt 5 -or (Get-Gap $was $after) -gt 1) { $bad++; "NOT  $row" } else { "ok   $row" }
  $n++
}
exit $bad
