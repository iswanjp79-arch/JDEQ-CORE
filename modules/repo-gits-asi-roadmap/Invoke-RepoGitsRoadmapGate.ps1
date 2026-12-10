$ErrorActionPreference = 'Stop'
$ModuleDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ManifestPath = Join-Path $ModuleDir 'asi_roadmap_manifest.json'
$PythonPath = Join-Path $ModuleDir 'roadmap_engine.py'

Write-Host "[GATE] Validating Manifest JSON Schema..."
if (-not (Test-Path -LiteralPath $ManifestPath)) { throw "Manifest missing" }
$JsonContent = Get-Content -LiteralPath $ManifestPath -Raw | ConvertFrom-Json
Write-Host "  [PASS] JSON valid. Module: $($JsonContent.module_id)"

Write-Host "[GATE] Executing Python Roadmap Engine..."
$PyResult = & python $PythonPath 2>&1
Write-Host $PyResult
if ($LASTEXITCODE -ne 0) { throw "Python engine validation failed" }

Write-Host "[GATE] Computing SHA-256 for module artifacts..."
$Files = @('asi_roadmap_manifest.json', 'roadmap_engine.py', 'Invoke-RepoGitsRoadmapGate.ps1')
foreach ($f in $Files) {
    $p = Join-Path $ModuleDir $f
    if (Test-Path -LiteralPath $p) {
        $hash = (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash
        Write-Host "  [HASH] $f : $hash"
    }
}
Write-Host "[GATE] Module verification complete."