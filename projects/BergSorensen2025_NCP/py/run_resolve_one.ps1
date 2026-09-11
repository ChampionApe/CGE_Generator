# Re-solve EB_OPT for one model with the Uhat objective in a private GAMS folder, optionally warm-started from a tax path.
# Usage: powershell -File run_resolve_one.ps1 -Model GRH2M0_SENS6CGE [-StartPath GRH2M0_CDCGE_EB_OPT_Uhat] [-Suffix Uhat]
param([string]$Model, [string]$StartPath = "", [string]$Suffix = "Uhat", [string]$StartMode = "homotopy", [string]$WarmState = "EB_HR", [string]$Band = "none")
$py = "C:\Users\sxj477\AppData\Local\anaconda3\envs\GAMS46\python.exe"
$script = "C:\Users\sxj477\Documents\GitHub\CGE_Generator\projects\BergSorensen2025_NCP\py\resolve_EB_OPT.py"
$logs = "C:\Users\sxj477\Documents\GitHub\CGE_Generator\projects\BergSorensen2025_NCP\local\logs"
$work = "C:\Users\sxj477\Documents\GitHub\CGE_Generator\work_folder\resolve_$Model"
$env:PYTHONUTF8 = "1"
Set-Location "C:\Users\sxj477\Documents\GitHub\CGE_Generator\py"
$log = Join-Path $logs "resolve_${Model}_${Suffix}.log"
"START $(Get-Date -Format s) startPath=$StartPath" | Out-File -FilePath $log -Encoding utf8
if ($StartPath -ne "") { & $py $script $Model Uhat $Suffix $work $StartPath $StartMode $WarmState 2>&1 | Out-File -FilePath $log -Append -Encoding utf8 }
else { & $py $script $Model Uhat $Suffix $work "none" "homotopy" $WarmState $Band 2>&1 | Out-File -FilePath $log -Append -Encoding utf8 }
"EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File -FilePath $log -Append -Encoding utf8
