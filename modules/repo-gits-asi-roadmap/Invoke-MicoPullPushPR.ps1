#Requires -Version 7.0
[CmdletBinding()]
param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

$status = git status --porcelain
if ($status) { throw "Working tree is dirty." }

$currentBranch = git rev-parse --abbrev-ref HEAD
if ($currentBranch -eq 'main') { throw "Cannot push feature branch from main." }

git fetch origin
git fetch origin main:refs/remotes/origin/main
$isAncestor = git merge-base --is-ancestor main origin/main
if ($LASTEXITCODE -ne 0) { throw "Local main is not an ancestor of origin/main. Divergence detected." }

$remoteBranchExists = git ls-remote --heads origin $currentBranch
if ($remoteBranchExists) {
    git pull --ff-only origin $currentBranch
}

git diff --check
if ($LASTEXITCODE -ne 0) { throw "git diff --check failed (whitespace errors)." }

git push -u origin $currentBranch
if ($LASTEXITCODE -ne 0) { throw "Push failed." }

$ghInstalled = Get-Command gh -ErrorAction SilentlyContinue
$ghAuthed = $false
if ($ghInstalled) {
    gh auth status *> $null
    if ($LASTEXITCODE -eq 0) { $ghAuthed = $true }
}

if ($ghAuthed) {
    $prUrl = gh pr list --repo "iswanjp79-arch/JDEQ-CORE" --state open --base main --head $currentBranch --json url --jq '.[0].url // empty'
    if (-not $prUrl) {
        gh pr create --repo "iswanjp79-arch/JDEQ-CORE" --base main --head $currentBranch --title "feat: $currentBranch" --body "Automated PR from Invoke-MicoPullPushPR.ps1" --label "status:awaiting-ag04-and-l0"
    } else {
        gh pr edit $prUrl --add-label "status:awaiting-ag04-and-l0"
    }
} else {
    $url1 = "https://github.com/iswanjp79-arch/JDEQ-CORE/compare/main...feat/phase-00-auto-pr-gits-engine-086?expand=1"
    $url2 = "https://github.com/iswanjp79-arch/JDEQ-CORE/compare/main...feat/phase-00-jupyter-notebooks-080?expand=1"
    Write-Host "gh CLI not authenticated or not installed. Please create PR manually at:"
    Write-Host $url1
    Write-Host $url2
}
