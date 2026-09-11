# Sequentially re-solve EB_OPT with the Uhat objective for the main model and the four sensitivity models.
# Launched detached (Start-Process) so that it survives the interactive session's memory watchdog.
$py = "C:\Users\sxj477\AppData\Local\anaconda3\envs\GAMS46\python.exe"
$script = "C:\Users\sxj477\Documents\GitHub\CGE_Generator\projects\BergSorensen2025_NCP\py\resolve_EB_OPT.py"
$logs = "C:\Users\sxj477\Documents\GitHub\CGE_Generator\projects\BergSorensen2025_NCP\local\logs"
$env:PYTHONUTF8 = "1"
Set-Location "C:\Users\sxj477\Documents\GitHub\CGE_Generator\py"
foreach ($name in @("GRH2M0_CDCGE", "GRH2M0_SENS1CGE", "GRH2M0_SENS2CGE", "GRH2M0_SENS3CGE", "GRH2M0_SENS4CGE")) {
    $log = Join-Path $logs "resolve_${name}_Uhat.log"
    "START $(Get-Date -Format s)" | Out-File -FilePath $log -Encoding utf8
    & $py $script $name Uhat Uhat 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
    "EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File -FilePath $log -Append -Encoding utf8
}
"ALL_DONE $(Get-Date -Format s)" | Out-File -FilePath (Join-Path $logs "resolve_all_done.txt") -Encoding utf8
