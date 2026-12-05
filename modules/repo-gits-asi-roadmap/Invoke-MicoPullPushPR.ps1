#Requires -Version 7.0
[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [Parameter(Mandatory=$true)]
    [ValidateSet('Status','Fetch','Pull','SyncFeatureFromMain','PushPR')]
    [string]$Action,
    [string]$ExpectedChangeOrderId
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Invoke-Git {
    param([string[]]$Arguments)
    $out = & git @Arguments 2>&1
    $code = $LASTEXITCODE
    $outLines = @()
    if ($null -ne $out) {
        $outLines = @($out | ForEach-Object { [string]$_ })
    }
    $strOut = ($outLines -join "`n").Trim()
    return [PSCustomObject]@{ Output = $strOut; ExitCode = $code }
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

function Assert-OriginUrl {
    $fetch = (Invoke-Git @('remote', 'get-url', 'origin')).Output
    $push = (Invoke-Git @('remote', 'get-url', '--push', 'origin')).Output

    $allowed = @(
        'https://github.com/iswanjp79-arch/JDEQ-CORE.git',
        'git@github.com:iswanjp79-arch/JDEQ-CORE.git',
        'ssh://git@github.com/iswanjp79-arch/JDEQ-CORE.git'
    )

    if ($fetch -notin $allowed -or $push -notin $allowed) {
        $isFixture = $false

        if ($env:MICO_GIT_TEST_MODE -eq '1' -and
            -not [string]::IsNullOrWhiteSpace($env:TEMP)) {

            $rootRes = Invoke-Git @('rev-parse', '--show-toplevel')

            $tempRoot = [System.IO.Path]::GetFullPath($env:TEMP).TrimEnd(
                [System.IO.Path]::DirectorySeparatorChar,
                [System.IO.Path]::AltDirectorySeparatorChar
            )

            $prefix = $tempRoot + [System.IO.Path]::DirectorySeparatorChar
            $repoRoot = [System.IO.Path]::GetFullPath($rootRes.Output)

            $fetchUri = $null
            $pushUri = $null

            $fetchLocal = [System.Uri]::TryCreate(
                $fetch,
                [System.UriKind]::Absolute,
                [ref]$fetchUri
            ) -and $fetchUri.IsFile

            $pushLocal = [System.Uri]::TryCreate(
                $push,
                [System.UriKind]::Absolute,
                [ref]$pushUri
            ) -and $pushUri.IsFile

            if ($fetchLocal -and $pushLocal) {
                $fetchPath = [System.IO.Path]::GetFullPath($fetchUri.LocalPath)
                $pushPath = [System.IO.Path]::GetFullPath($pushUri.LocalPath)

                $repoIsTemp = $repoRoot.StartsWith(
                    $prefix,
                    [System.StringComparison]::OrdinalIgnoreCase
                )

                $remoteIsTemp = (
                    $fetchPath.StartsWith($prefix, [System.StringComparison]::OrdinalIgnoreCase) -and
                    $pushPath.StartsWith($prefix, [System.StringComparison]::OrdinalIgnoreCase) -and
                    $fetchPath -eq $pushPath
                )

                $isFixture = $repoIsTemp -and $remoteIsTemp
            }
        }

        if (-not $isFixture) {
            throw "HOLD_INVALID_REMOTE_URL: fetch=$fetch, push=$push"
        }
    }
}

function Get-RepoStatus {
    $rootRes = Invoke-Git @('rev-parse', '--show-toplevel')
    $branchRes = Invoke-Git @('rev-parse', '--abbrev-ref', 'HEAD')
    $headRes = Invoke-Git @('rev-parse', 'HEAD')
    $statusRes = Invoke-Git @('status', '--porcelain=v2', '--untracked-files=all')

    $upstreamRes = Invoke-Git @('rev-parse', '--abbrev-ref', '@{upstream}')
    $upstream = if ($upstreamRes.ExitCode -eq 0) { $upstreamRes.Output } else { "" }

    $ahead = 0
    $behind = 0
    if ($upstream) {
        $countRes = Invoke-Git @('rev-list', '--left-right', '--count', "HEAD...$upstream")
        if ($countRes.ExitCode -eq 0) {
            $parts = $countRes.Output -split '\s+'
            if ($parts.Length -ge 2) {
                $ahead = [int]$parts[0]
                $behind = [int]$parts[1]
            }
        }
    }

    return [PSCustomObject]@{
        RepoRoot = $rootRes.Output
        Branch = $branchRes.Output
        HeadSha = $headRes.Output
        IsClean = [string]::IsNullOrWhiteSpace($statusRes.Output)
        Upstream = $upstream
        Ahead = $ahead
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
            Assert-OriginUrl
            if ($PSCmdlet.ShouldProcess("origin", "Fetch")) {
                $res = Invoke-Git @('fetch', 'origin')
                if ($res.ExitCode -ne 0) { throw "HOLD_FETCH_FAILED: $($res.Output)" }
                Write-Host "SUCCESS: Fetch completed."
            }
        }
        'Pull' {
            Assert-OriginUrl
            $status = Get-RepoStatus
            if (-not $status.IsClean) { throw "HOLD_DIRTY_WORKING_TREE" }
            if (-not $status.Upstream) { throw "HOLD_NO_UPSTREAM" }
            if (-not $status.Upstream.StartsWith('origin/')) { throw "HOLD_UPSTREAM_NOT_ORIGIN" }
            if ($PSCmdlet.ShouldProcess("origin", "Pull --ff-only")) {
                $fRes = Invoke-Git @('fetch', 'origin')
                if ($fRes.ExitCode -ne 0) { throw "HOLD_FETCH_FAILED: $($fRes.Output)" }
                $mRes = Invoke-Git @('merge', '--ff-only', '@{upstream}')
                if ($mRes.ExitCode -ne 0) { throw "HOLD_MERGE_FAILED: $($mRes.Output)" }
                Write-Host "SUCCESS: Pull (ff-only) completed."
            }
        }
        'SyncFeatureFromMain' {
            Assert-OriginUrl
            $status = Get-RepoStatus
            if (-not $status.Branch.StartsWith('feat/')) { throw "HOLD_NOT_FEATURE_BRANCH" }
            if (-not $status.IsClean) { throw "HOLD_DIRTY_WORKING_TREE" }

            $fRes = Invoke-Git @('fetch', 'origin', 'main')
            if ($fRes.ExitCode -ne 0) { throw "HOLD_FETCH_FAILED: $($fRes.Output)" }

            $mtRes = Invoke-Git @('merge-tree', '--write-tree', 'HEAD', 'origin/main')
            if ($mtRes.ExitCode -ne 0) {
                throw "HOLD_MERGE_CONFLICT_DETECTED"
            }

            if ($PSCmdlet.ShouldProcess("origin/main", "Merge into $($status.Branch)")) {
                $mRes = Invoke-Git @('merge', '--no-ff', '--no-edit', 'origin/main')
                if ($mRes.ExitCode -ne 0) { throw "HOLD_MERGE_FAILED: $($mRes.Output)" }
                Write-Host "SUCCESS: Synced from main."
            }
        }
        'PushPR' {
            Assert-OriginUrl
            $status = Get-RepoStatus
            if ($status.Branch -eq 'main') { throw "HOLD_PUSH_TO_MAIN_PROHIBITED" }
            if (-not $status.Branch.StartsWith('feat/')) { throw "HOLD_NOT_FEATURE_BRANCH" }
            if (-not $status.IsClean) { throw "HOLD_DIRTY_WORKING_TREE" }

            $ancestorRes = Invoke-Git @('merge-base', '--is-ancestor', 'origin/main', 'HEAD')
            if ($ancestorRes.ExitCode -ne 0) { throw "HOLD_ORIGIN_MAIN_NOT_ANCESTOR" }

            $commitsAhead = [int](Invoke-Git @('rev-list', '--count', "origin/main..HEAD")).Output
            if ($commitsAhead -lt 1) { throw "HOLD_NO_COMMITS_AHEAD" }

            if ($PSCmdlet.ShouldProcess("origin", "Push $($status.Branch)")) {
                $pRes = Invoke-Git @('push', '--set-upstream', 'origin', "HEAD:refs/heads/$($status.Branch)")
                if ($pRes.ExitCode -ne 0) { throw "HOLD_PUSH_FAILED: $($pRes.Output)" }
                Write-Host "PUSHED_PENDING_PR_WORKFLOW"
                Write-Host "Compare URL: https://github.com/iswanjp79-arch/JDEQ-CORE/compare/main...$($status.Branch)?expand=1"
            }
        }
    }
} catch {
    Write-Error $_.Exception.Message
    exit 1
}
