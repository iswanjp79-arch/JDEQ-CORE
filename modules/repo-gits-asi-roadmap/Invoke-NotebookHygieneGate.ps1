[CmdletBinding()]
param([string]$RepoRoot = 'D:\MICO_SSOT\JDEQ-CORE')

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $RepoRoot
$Failures = @()

# 1. Check 5 artifacts
$Artifacts = @(
    'modules/repo-gits-asi-roadmap/lesson05_jupyter_notebooks_manifest.json',
    'modules/repo-gits-asi-roadmap/lesson05_jupyter_notebooks_roadmap.md',
    'modules/repo-gits-asi-roadmap/notebook_tips.py',
    'modules/repo-gits-asi-roadmap/prompt-notebook-helper.md',
    'modules/repo-gits-asi-roadmap/Invoke-NotebookHygieneGate.ps1'
)
foreach ($a in $Artifacts) {
    if (-not (Test-Path -LiteralPath (Join-Path $RepoRoot $a))) {
        $Failures += "Missing artifact: $a"
    }
}

# 2. Validate JSON
try {
    $json = Get-Content -Raw -LiteralPath (Join-Path $RepoRoot 'modules/repo-gits-asi-roadmap/lesson05_jupyter_notebooks_manifest.json') | ConvertFrom-Json
} catch {
    $Failures += "Invalid JSON manifest: $_"
}

# 3. Validate Python AST
$pyPath = Join-Path $RepoRoot 'modules/repo-gits-asi-roadmap/notebook_tips.py'
$pyCheck = & python -B -c "import ast, sys; ast.parse(open(sys.argv[1], encoding='utf-8').read())" $pyPath 2>&1
if ($LASTEXITCODE -ne 0) { $Failures += "Python AST validation failed: $pyCheck" }

# 4. Validate PowerShell AST
$psPath = Join-Path $RepoRoot 'modules/repo-gits-asi-roadmap/Invoke-NotebookHygieneGate.ps1'
$tokens = $null; $errors = $null
[System.Management.Automation.Language.Parser]::ParseFile($psPath, [ref]$tokens, [ref]$errors) | Out-Null
if (@($errors).Count -gt 0) { $Failures += "PowerShell AST validation failed: $($errors[0].Message)" }

# 5. Check .gitignore
$gitIgnorePath = Join-Path $RepoRoot '.gitignore'
if (Test-Path $gitIgnorePath) {
    $ignoreContent = Get-Content $gitIgnorePath
    $rules = @($ignoreContent | Where-Object { $_.Trim() -eq '.ipynb_checkpoints/' })
    if ($rules.Count -ne 1) {
        $Failures += ".gitignore must contain exactly one '.ipynb_checkpoints/' rule. Found: $($rules.Count)"
    }
} else {
    $Failures += ".gitignore not found"
}

# 6. Check for dirty files
$dirtyCheck = @(git ls-files --others --exclude-standard | Where-Object { $_ -match '\.ipynb$|__pycache__|\.env$' })
if ($dirtyCheck.Count -gt 0) {
    $Failures += "Dirty files detected in workspace: $($dirtyCheck -join ', ')"
}

if ($Failures.Count -gt 0) {
    Write-Host "STATUS: HOLD/FAIL" -ForegroundColor Red
    $Failures | ForEach-Object { Write-Host " - $_" -ForegroundColor Red }
    exit 1
} else {
    Write-Host "STATUS: PASS" -ForegroundColor Green
    exit 0
}