param (
    [string]$RepoPath = "D:\MICO_SSOT\JDEQ-CORE"
)

$ErrorActionPreference = 'Stop'
Write-Host "Starting Notebook Hygiene Gate..."

$allowlist = @(
    "modules/repo-gits-asi-roadmap/lesson05_jupyter_notebooks_manifest.json",
    "modules/repo-gits-asi-roadmap/lesson05_jupyter_notebooks_roadmap.md",
    "modules/repo-gits-asi-roadmap/notebook_tips.py",
    "modules/repo-gits-asi-roadmap/prompt-notebook-helper.md",
    "modules/repo-gits-asi-roadmap/Invoke-NotebookHygieneGate.ps1"
)

Push-Location $RepoPath
try {
    # 1. Check existence of 5 artifacts
    foreach ($file in $allowlist) {
        if (-not (Test-Path $file)) {
            Write-Host "FAIL: Missing artifact $file"
            exit 1
        }
    }

    # 2. Manifest JSON validity
    $manifest = Get-Content "modules/repo-gits-asi-roadmap/lesson05_jupyter_notebooks_manifest.json" -Raw | ConvertFrom-Json
    if (-not $manifest.task_id) { Write-Host "FAIL: Manifest invalid"; exit 1 }

    # 3. Python syntax validation
    $pyOutput = python -B -c "import ast; ast.parse(open('modules/repo-gits-asi-roadmap/notebook_tips.py').read())" 2>&1
    if ($LASTEXITCODE -ne 0) { Write-Host "FAIL: Python syntax error in notebook_tips.py. $pyOutput"; exit 1 }

    # 4. PowerShell AST validation
    $psCode = Get-Content "modules/repo-gits-asi-roadmap/Invoke-NotebookHygieneGate.ps1" -Raw
    $tokens = $null; $errors = $null
    [System.Management.Automation.Language.Parser]::ParseInput($psCode, [ref]$tokens, [ref]$errors) | Out-Null
    if ($errors.Count -gt 0) { Write-Host "FAIL: PowerShell syntax error in Invoke-NotebookHygieneGate.ps1"; exit 1 }

    # 5. .gitignore check
    $gitignoreContent = Get-Content ".gitignore" -Raw
    $checkpointsCount = ([regex]::Matches($gitignoreContent, "\.ipynb_checkpoints/")).Count
    if ($checkpointsCount -ne 1) {
        Write-Host "FAIL: .gitignore must contain exactly one .ipynb_checkpoints/ rule."
        exit 1
    }

    # 6. Dirty files check
    $status = git status --porcelain
    $dirtyIpynb = $status | Where-Object { $_ -match "\.ipynb" }
    $secrets = $status | Where-Object { $_ -match "\.env" -or $_ -match "secret" }
    if ($dirtyIpynb) { Write-Host "FAIL: Dirty .ipynb files detected."; exit 1 }
    if ($secrets) { Write-Host "FAIL: Potential secret files detected."; exit 1 }

    # 7. Allowlist compliance
    $stagedFiles = git diff --cached --name-only
    $changedFiles = git diff --name-only
    $allChanged = $stagedFiles + $changedFiles | Select-Object -Unique
    foreach ($f in $allChanged) {
        if ($f -notin $allowlist -and $f -ne ".gitignore") {
            Write-Host "FAIL: File $f is outside the allowlist."
            exit 1
        }
    }

    Write-Host "PASS: Notebook Hygiene Gate passed."
    exit 0
} finally {
    Pop-Location
}