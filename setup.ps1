$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
function Invoke-GuardSetup([string]$Program, [string[]]$Options) {
    & $Program @Options
    if ($LASTEXITCODE -ne 0) { throw "Step failed: $Program $Options" }
}
if (-not (Test-Path .venv\Scripts\python.exe)) {
    Invoke-GuardSetup python @('-m', 'venv', '.venv')
}
$env:Path = "$PSScriptRoot\.venv\Scripts;$env:Path"
$env:MPLBACKEND = 'Agg'
Invoke-GuardSetup python @('-m','pip','install','-r','requirements.txt')
Invoke-GuardSetup npm.cmd @('--prefix','frontend','ci','--no-audit')
Invoke-GuardSetup python @('-m','ml.dataset')
Invoke-GuardSetup python @('-m','ml.explore')
Invoke-GuardSetup python @('-m','ml.train')
Invoke-GuardSetup npm.cmd @('--prefix','frontend','run','build')
Write-Output 'Ready. Run .\start.ps1'
