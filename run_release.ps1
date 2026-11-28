$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
$Python = Join-Path $Root ".venv\Scripts\python.exe"
$Steps = @(
  "src\build_modis_manifest.py",
  "src\audit_modis_tiles.py",
  "src\build_national_products.py",
  "src\summarize_results.py",
  "src\render_atlas.py",
  "src\build_report.py"
)
foreach ($Step in $Steps) {
  Write-Host "RUNNING $Step" -ForegroundColor Green
  & $Python $Step
  if ($LASTEXITCODE -ne 0) { throw "Release build failed at $Step" }
}
Write-Host "Syria Green Watch release products built." -ForegroundColor Green
