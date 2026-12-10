# Closes the BSERT sheets that this set opened from Documents\BSERT Drawings (unsaved, unmodified copies),
# then runs open_in_acad.ps1 to copy the last build in and reopen them. Other drawings are not touched.
$log = 'C:\Users\Public\BSERT\refresh.log'
$out = @()
try {
  $dst = Join-Path $env:USERPROFILE 'Documents\BSERT Drawings'
  $acad = [Runtime.InteropServices.Marshal]::GetActiveObject('AutoCAD.Application')
  foreach ($d in @($acad.Documents)) {
    if ($d.FullName -like "$dst\E-*.dwg") {
      if ($d.Saved) { $n = $d.Name; $d.Close($false); $out += "closed $n" } else { $out += "SKIP modified $($d.Name)" }
    }
  }
} catch { $out += "ERR: $_" }
$out | Out-File $log
& 'C:\Users\Public\BSERT\acad\open_in_acad.ps1'
