# Overnight runner: execute the new sensitivity notebooks headlessly (GAMS46 kernel), sequentially, with logs.
# Order: cheap shocks-only runs first (SENS7, SENS8 on the main calibrated instance), then the full chains (SENS6, SENS5).
# Launch detached:  Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File <this file> [-Notebooks a.ipynb,b.ipynb] [-Tag name]" -WindowStyle Hidden
param([string[]]$Notebooks = @(), [string]$Tag = "sens_chain")
$proj = "C:\Users\sxj477\Documents\GitHub\CGE_Generator\projects\BergSorensen2025_NCP"
$jupyter = "C:\Users\sxj477\AppData\Local\anaconda3\envs\GAMS46\Scripts\jupyter.exe"
$logs = Join-Path $proj "local\logs"
$env:PYTHONUTF8 = "1"
Set-Location $proj
$defaultNotebooks = @(
    "SENS7_3_Shocks.ipynb",
    "SENS8_3_Shocks.ipynb",
    "SENS6_1_Data.ipynb", "SENS6_2_CGE.ipynb", "SENS6_3_Shocks.ipynb",
    "SENS5_1_Data.ipynb", "SENS5_2_CGE.ipynb", "SENS5_3_Shocks.ipynb"
)
# NB: PowerShell variable names are case-insensitive, so the parameter must not share a name with the default list
$runList = if ($Notebooks.Count -gt 0) { (($Notebooks -join ",") -split ",") | ForEach-Object { $_.Trim() } | Where-Object { $_ } } else { $defaultNotebooks }  # -File passes "a,b,c" as one string
$summary = Join-Path $logs "${Tag}_summary.log"
"CHAIN START $(Get-Date -Format s)" | Out-File -FilePath $summary -Encoding utf8
foreach ($nb in $runList) {
    $base = [System.IO.Path]::GetFileNameWithoutExtension($nb)
    $log = Join-Path $logs "nb_$base.log"
    $out = Join-Path $proj "local\logs\executed_$base.ipynb"
    "START $base $(Get-Date -Format s)" | Out-File -FilePath $summary -Append -Encoding utf8
    & $jupyter nbconvert --to notebook --execute --ExecutePreprocessor.kernel_name=gams46 --ExecutePreprocessor.timeout=-1 --output $out $nb 2>&1 | Out-File -FilePath $log -Encoding utf8
    $code = $LASTEXITCODE
    "EXIT $base code=$code $(Get-Date -Format s)" | Out-File -FilePath $summary -Append -Encoding utf8
    if ($code -ne 0) { "FAILED: $base (exit $code); continuing with the next notebook" | Out-File -FilePath $summary -Append -Encoding utf8 }
}
"CHAIN DONE $(Get-Date -Format s)" | Out-File -FilePath $summary -Append -Encoding utf8
