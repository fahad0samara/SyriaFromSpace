$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$py=if($env:SFS_PYTHON){$env:SFS_PYTHON}else{Join-Path $root '..\\.venv\\Scripts\\python.exe'}
if(-not (Test-Path $py)){$py=(Get-Command python).Source}
$apiPort=if($env:SFS_API_PORT){[int]$env:SFS_API_PORT}else{8008}
$uiPort=if($env:SFS_UI_PORT){[int]$env:SFS_UI_PORT}else{8009}
$env:SFS_API_PORT=[string]$apiPort
if(-not (Get-NetTCPConnection -LocalPort $apiPort -State Listen -ErrorAction SilentlyContinue)){Start-Process -FilePath $py -ArgumentList @((Join-Path $PSScriptRoot 'server.py')) -WorkingDirectory $PSScriptRoot -WindowStyle Hidden}
if(-not (Get-NetTCPConnection -LocalPort $uiPort -State Listen -ErrorAction SilentlyContinue)){Start-Process -FilePath $py -ArgumentList @('-m','http.server',$uiPort,'--bind','127.0.0.1','--directory',$PSScriptRoot) -WorkingDirectory $PSScriptRoot -WindowStyle Hidden}
Start-Sleep -Seconds 2
try{Invoke-RestMethod ("http://127.0.0.1:{0}/api/health" -f $apiPort) -TimeoutSec 10 | ConvertTo-Json -Compress}catch{Write-Error $_;exit 1}
Write-Host ("Map UI: http://127.0.0.1:{0}/" -f $uiPort)
