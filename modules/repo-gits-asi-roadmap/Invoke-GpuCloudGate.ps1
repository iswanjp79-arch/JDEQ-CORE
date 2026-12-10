<#
Invoke-GpuCloudGate.ps1 - READ-ONLY GPU/Cloud capability gate.
No installation. No modification. Telemetry to stdout only.
#>
$ErrorActionPreference = 'Stop'

$Report = [ordered]@{
    gate              = "Invoke-GpuCloudGate"
    timestamp_utc     = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
    powershell        = $PSVersionTable.PSVersion.ToString()
    python_executable = $null
    python_version    = $null
    nvidia_smi_exe    = $null
    nvidia_smi_raw    = $null
    torch_probe       = $null
    artifacts         = [ordered]@{}
}

if ($PSVersionTable.PSVersion.Major -lt 7) {
    Write-Host "[WARN] PowerShell < 7 detected" -ForegroundColor Yellow
}

$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    $Report.python_executable = $py.Source
    $Report.python_version    = (& python --version 2>&1).ToString().Trim()
}

$smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
if ($smi) {
    $Report.nvidia_smi_exe = $smi.Source
    try {
        $Report.nvidia_smi_raw = (& nvidia-smi --query-gpu=name,driver_version --format=csv,noheader 2>&1 | Out-String).Trim()
    } catch {
        $Report.nvidia_smi_raw = "ERROR: $_"
    }
}

if ($py) {
    $probeCmd = "import importlib`ntry:`n    t = importlib.import_module('torch')`n    print(t.__version__, t.cuda.is_available())`nexcept ImportError:`n    print('SKIPPED_MISSING_TORCH')`nexcept Exception as e:`n    print('ERROR:', str(e))"
    $Report.torch_probe = (& python -B -c $probeCmd 2>&1 | Out-String).Trim()
}

$ModuleDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ExpectedArtifacts = @(
    'lesson03_gpu_cloud_manifest.json',
    'lesson03_gpu_cloud_roadmap.md',
    'gpu_check.py',
    'Invoke-GpuCloudGate.ps1'
)
foreach ($f in $ExpectedArtifacts) {
    $p = Join-Path $ModuleDir $f
    $Report.artifacts[$f] = if (Test-Path -LiteralPath $p) { "PRESENT" } else { "MISSING" }
}

$Report | ConvertTo-Json -Depth 6