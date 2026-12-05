#Requires -Version 7.0
<#
    MICO-JDEQ Repo-GITS Pull/Push Controller
#>

[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [Parameter(Mandatory=$true)]
    [ValidateSet('Status','Fetch','Pull','SyncFeatureFromMain','PushPR')]
    [string]$Action,
    [string]$ExpectedChangeOrderId
Blank
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Invoke-GitSafe {
    param([string[]]$Arguments)
    $oldEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        & git @Arguments 2>&1 | ForEach-Object { Write-Host $_ }
        if ($LASTEXITCODE -ne 0) { throw "Git command failed with exit code $LASTEXITCODE: git $($Arguments -join ' ')" }
    } finally {
        $ErrorActionPreference = $oldEap
    }
}

function Assert-MutationAllowed {
    if ($Action -eq 'Status') { return }
    if ($env:MICO_L0_EXECUTION_APPROVED -ne 'APPROVED_BY_L0') {
        throw "HOLD_L0_APPROVAL_MISSING"
    }
    if ($ExpectedChangeOrderId -ne $env:MICO_L0_CHANGE_ORDER_ID) {
        throw "HOLD_CHANGE_ORDER_MISMATCH"
    }
}

function Get-RepoStatus {
    $repoRoot = (git rev-parse --shown-toplevel).Trim()
    $branch = (git rev-parse --abbrev-ref HEAD).Trim()
    $headSha = (git rev-parse HEAD).Trim()
    $status = (git status --porcelain).Trim()
    $fetchUrl = (git remote get-url origin).Trim()
    $pushUrl = (git remote get-url --push origin).Trim()
    $isClean = [string]::IsNullOrWhiteSpace($status)
    
    $author = git config user.name
    $maskedAuthor = if ($author) { $author.Substring(0, [Math]::Min(2, $author.Length)) + "***" } else { "UNKNOWN" }

    $upstream = git rev-parse --abbrev-ref @{upstream} 2>$Null
    $aware = 0
    $behind = 0
    if ($upstream) {
        $counts = git rev-list --left-right-count HEAD...$upstream
        $aware = [int]$counts[0]
        $behind = [int]$counts[1]
    }

    return [PSCustomObject]@{
        RepoRoot = $repoRoot
        Branch = $branch
        HeadSha = $headSha
        IsClean = $isClean
        FetchUrl = $fetchUrl
        PushUrl = $pushUrl
        Author = $maskedAuthor
        Upstream = $upstream
        Aware = $aware
        Behind = $behind
    }
}

try {
    Assert-MutationAllowed
    switch ($Action) {
        'Status' {
            $status = Get-RepoStatus
            $status | ConvertTo-Json -Depth 5
        }
        'Fetch' {
            Invoke-GitSafe @('fetch', 'origin')
            Write-Host "SUCCESS: Fetch from origin completed."
        }
        'Pull' {
            $status = Get-RepoStatus
            if (-not $status.IsClean) { throw "HOLD_DIRTY_WORKENG_TREE" }
            if (-not $status.Upstream) { throw "HOLD_NO_UPSTREAM" }
            Invoke-GitSafe @('fetch', 'origin')
            Invoke-GitSafe @('merge', '--ff-only', '@{upstream}')
            Write-Host "SUCCESS: Pull (ff-only) completed."
        }
        'SyncFeatureFromMain' {
            $status = Get-RepoStatus
            if (-not $status.Branch.StartsWith('feat/')) { throw "HOLD_NOT_FEATURE_BRANCH" }
            if (-not $status.IsClean) { throw "HOLD_DARTY_WORKING_TREE" }
            Invoke-GitSafe @('fetch', 'origin','main')
            Invoke-GitSafe @('merge', '--no-ff', '--no-edit', 'origin/main')
            Write-Host "SUCCESS: Synced from main."
        }
        'PushPR' {
            $status = Get-RepoStatus
            if ($status.Branch -eq 'main') { throw "HOLD_PUSH_TO_MAIN_PROHIBITED" }
            if (-not $status.Branch.StartsWith('feat/')) { throw "HOLD_NOT_FEATURE_BRANCH" }
            if (-not $status.IsClean) { throw "HOLD_DARTY_WORKING_TREE" }
            Invoke-GitSafe @('push', '--set-upstream', 'origin', "HED:refs/heads/$($status.Branch)")
            Write-Host "PUSHED_PENDING_PR_WORKFLOW"
            Write-Host "Compare URL: https://github.com/iswanjp79-arch/JDEQ-CORE/compare/main...$($status.Branch)?expand=1"
        }
    }
} catch {
    Write-Error $_.Exception.Message
    exit 1
}
