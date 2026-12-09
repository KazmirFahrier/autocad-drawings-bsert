# Copies the last build to Documents\BSERT Drawings and opens each sheet in the running AutoCAD Electrical.
$log = 'C:\Users\Public\BSERT\open.log'
$out = @()
try {
  $run = (Get-Content 'C:\Users\Public\BSERT\last_run.txt' -Raw).Trim()
  $dst = Join-Path $env:USERPROFILE 'Documents\BSERT Drawings'
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  Copy-Item "$run\dwg\*.dwg" $dst -Force
  Copy-Item "$run\pdf\*.pdf" $dst -Force
  $out += "copied to $dst"
  $acad = [Runtime.InteropServices.Marshal]::GetActiveObject('AutoCAD.Application')
  foreach ($f in Get-ChildItem "$dst\*.dwg" | Sort-Object Name) {
    $open = @($acad.Documents) | Where-Object { $_.FullName -eq $f.FullName }
    if (-not $open) { $d = $acad.Documents.Open($f.FullName); $d.SendCommand("_.ZOOM _E "); $out += "opened $($f.Name)" }
  }
  $out += "docs: " + ((@($acad.Documents) | ForEach-Object { $_.Name }) -join ', ')
} catch { $out += "ERR: $_" }
$out | Out-File $log
