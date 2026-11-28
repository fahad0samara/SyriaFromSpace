$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
$Python = Join-Path $Root ".venv\Scripts\python.exe"
$Steps = @(
  "src\fetch_boundary.py",
  "src\stac_feasibility_scan.py",
  "src\winter_inventory.py",
  "src\inventory_summary.py",
  "src\spatial_coverage_audit.py",
  "src\build_modis_early_composites.py",
  "src\build_modis_winter_composites.py",
  "src\build_modis_manifest.py",
  "src\build_chirps_early_winter.py",
  "src\build_chirps_winter.py",
  "src\build_chirps_anomaly.py",
  "src\build_national_products.py",
  "src\summarize_results.py",
  "src\render_atlas.py",
  "src\build_report.py"
)
foreach ($Step in $Steps) {
  Write-Host "RUNNING $Step" -ForegroundColor Green
  & $Python $Step
  if ($LASTEXITCODE -ne 0) { throw "Pipeline failed at $Step" }
}
Write-Host "Syria Green Watch pipeline completed." -ForegroundColor Green

