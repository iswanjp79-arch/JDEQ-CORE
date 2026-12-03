# READ-ONLY Git Collaboration Gate (No Mutation)
$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path))

Write-Host "[GATE] Inspecting repository identity..."
Push-Location $RepoRoot
try {
    $Branch = (& git rev-parse --abbrev-ref HEAD).Trim()
    $Head   = (& git rev-parse HEAD).Trim()
    $Remote = (& git remote get-url origin).Trim()
    $Status = (& git status --porcelain)

    Write-Host "  Branch: $Branch"
    Write-Host "  Head  : $Head"
    Write-Host "  Remote: $Remote"
    Write-Host "  Status: $(if ($Status) { 'DIRTY' } else { 'CLEAN' })"

    $UserName  = (& git config user.name 2>$null)
    $UserEmail = (& git config user.email 2>$null)
    Write-Host "  Identity: $UserName <$UserEmail>"

    $GitignorePath = Join-Path $RepoRoot '.gitignore'
    if (Test-Path -LiteralPath $GitignorePath) {
        $Gi = Get-Content -LiteralPath $GitignorePath -Raw
        $RequiredPatterns = @('*.pt','*.pth','*.safetensors','*.gguf','.venv/','node_modules/','__pycache__/')
        foreach ($p in $RequiredPatterns) {
            if ($Gi -notmatch [regex]::Escape($p)) { Write-Host "  [WARN] Missing pattern: $p" -ForegroundColor Yellow }
        }
    }

    $TrackedModels = @(& git ls-files '*.pt' '*.pth' '*.safetensors' '*.gguf')
    Write-Host "  Tracked model files: $($TrackedModels.Count)"
    $TrackedModels | ForEach-Object { Write-Host "    - $_" }
} finally {
    Pop-Location
}