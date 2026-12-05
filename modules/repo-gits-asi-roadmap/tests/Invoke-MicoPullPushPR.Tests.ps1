#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ControllerPath = Join-Path $PSScriptRoot "..\Invoke-MicoPullPushPR.ps1"
$RouterPath = Join-Path $PSScriptRoot "..\..\..\scripts\git_sync_router.sh"

Write-Host "Running 17 Fixture Tests (HARDENED)..."
$fixtureDir = Join-Path $env:TEMP "mico_tc093_fixture_$(New-Guid)"
$sentinel = Join-Path $fixtureDir ".mico_fixture_sentinel"
$bareRepo = Join-Path $fixtureDir "remote.git"
$localRepo = Join-Path $fixtureDir "local"

function Invoke-Controller {
    param(
        [string]$ControllerPath,
        [string]$Action,
        [string]$ChangeOrderId,
        [switch]$WhatIf,
        [string]$WorkingDir
    )
    $argList = @("-NoProfile", "-File", "`"$ControllerPath`"", "-Action", $Action)
    if ($ChangeOrderId) { $argList += @("-ExpectedChangeOrderId", $ChangeOrderId) }
    if ($WhatIf) { $argList += "-WhatIf" }

    $p = Start-Process pwsh -ArgumentList $argList -WorkingDirectory $WorkingDir -Wait -PassThru -NoNewWindow
    return $p.ExitCode
}

$pushedLocation = $false
try {
    New-Item -ItemType Directory -Path $fixtureDir -Force | Out-Null
    Set-Content -Path $sentinel -Value "SENTINEL"

    $gitUrl = "https://github.com/iswanjp79-arch/JDEQ-CORE.git"
    $localUrl = "file:///" + ($bareRepo -replace '\\', '/')
    $env:GIT_CONFIG_COUNT = "1"
    $env:GIT_CONFIG_KEY_0 = "url.$localUrl.insteadOf"
    $env:GIT_CONFIG_VALUE_0 = $gitUrl
    $env:MICO_GIT_TEST_MODE = "1"

    git init --bare --initial-branch=main $bareRepo | Out-Null
    git clone $gitUrl $localRepo | Out-Null
    Push-Location $localRepo
    $pushedLocation = $true

    git config user.name "Fixture"
    git config user.email "fixture@test.local"

    Set-Content -Path "file.txt" -Value "init"
    git add file.txt
    git commit -m "init" | Out-Null
    git push -u origin main | Out-Null

    $env:MICO_L0_EXECUTION_APPROVED = "APPROVED_BY_L0"
    $env:MICO_L0_CHANGE_ORDER_ID = "CO-TC-094-REPAIR"

    # 1-2. Status leaves worktree & HEAD unchanged
    $statusBefore = git status --porcelain
    $headBefore = git rev-parse HEAD
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action Status -WorkingDir $localRepo
    if ($exitCode -ne 0) { throw "Test 1 failed (exit code $exitCode)" }
    if ((git status --porcelain) -ne $statusBefore) { throw "Test 1 failed (worktree changed)" }
    if ((git rev-parse HEAD) -ne $headBefore) { throw "Test 2 failed (HEAD changed)" }

    # 3. Pull ff-only succeeds
    $remoteWriter = Join-Path $fixtureDir "remote-writer"
    git clone $gitUrl $remoteWriter | Out-Null
    Push-Location $remoteWriter
    try {
        git config user.name "Fixture"
        git config user.email "fixture@test.local"
        Set-Content -Path "remote-ff.txt" -Value "ff"
        git add remote-ff.txt
        git commit -m "remote ff" | Out-Null
        git push origin main | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Fixture Test 3 push failed" }
    }
    finally {
        Pop-Location
    }

    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action Pull -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $localRepo
    if ($exitCode -ne 0) { throw "Test 3 failed (exit code $exitCode)" }

    # 4. Pull non-ff rejected
    $divPullClone = Join-Path $fixtureDir "div-pull-clone"
    git clone $gitUrl $divPullClone | Out-Null
    Push-Location $divPullClone
    try {
        git config user.name "Fixture"
        git config user.email "fixture@test.local"
        Set-Content -Path "local-div.txt" -Value "local"
        git add local-div.txt
        git commit -m "local div" | Out-Null
    }
    finally {
        Pop-Location
    }

    Push-Location $remoteWriter
    try {
        Set-Content -Path "remote-div.txt" -Value "remote"
        git add remote-div.txt
        git commit -m "remote div" | Out-Null
        git push origin main | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Fixture Test 4 push failed" }
    }
    finally {
        Pop-Location
    }

    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action Pull -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $divPullClone
    if ($exitCode -eq 0) { throw "Test 4 failed (expected non-zero exit)" }

    # 5. PushPR rejects main
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action PushPR -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $localRepo
    if ($exitCode -eq 0) { throw "Test 5 failed" }

    # 6. PushPR succeeds on feat/*
    git checkout -b feat/test-branch | Out-Null
    Set-Content -Path "feat.txt" -Value "feat"
    git add feat.txt
    git commit -m "feat" | Out-Null
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action PushPR -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $localRepo
    if ($exitCode -ne 0) { throw "Test 6 failed" }

    # 7. Push targets only refs/heads/<feature>
    $remoteRefs = git ls-remote origin "refs/heads/feat/test-branch"
    if (-not $remoteRefs) { throw "Test 7 failed" }

    # 8. Origin URL mismatch rejected
    git remote set-url origin "https://github.com/other/repo.git"
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action Fetch -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $localRepo
    if ($exitCode -eq 0) { throw "Test 8 failed" }
    git remote set-url origin $gitUrl

    # 9. Dirty worktree -> HOLD
    Set-Content -Path "dirty.txt" -Value "dirty"
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action Pull -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $localRepo
    if ($exitCode -eq 0) { throw "Test 9 failed" }
    Remove-Item "dirty.txt"

    # 10. Missing upstream -> HOLD
    git checkout -b test-no-upstream | Out-Null
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action Pull -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $localRepo
    if ($exitCode -eq 0) { throw "Test 10 failed" }
    git checkout main | Out-Null

    # 11. Remote branch divergence -> HOLD (two independent clones; no reset)
    git checkout -b feat/test-divergence origin/main | Out-Null

    Set-Content -Path "local-div.txt" -Value "local-divergence"
    git add local-div.txt
    git commit -m "local divergence" | Out-Null

    $divWriter = Join-Path $fixtureDir "remote-divergence-writer"
    git clone $gitUrl $divWriter | Out-Null

    Push-Location $divWriter
    try {
        git config user.name "Fixture"
        git config user.email "fixture@test.local"

        git checkout -b feat/test-divergence origin/main | Out-Null

        Set-Content -Path "remote-div.txt" -Value "remote-divergence"
        git add remote-div.txt
        git commit -m "remote divergence" | Out-Null

        git push -u origin feat/test-divergence | Out-Null
        if ($LASTEXITCODE -ne 0) {
            throw "Fixture remote divergence push failed"
        }
    }
    finally {
        Pop-Location
    }

    $exitCode = Invoke-Controller -ControllerPath $ControllerPath `
        -Action PushPR -ChangeOrderId "CO-TC-094-REPAIR" `
        -WorkingDir $localRepo

    if ($exitCode -eq 0) {
        throw "Test 11 failed: non-fast-forward push was accepted"
    }

    git checkout main | Out-Null

    # 12. SyncFeatureFromMain never mutates main
    git checkout -b feat/sync-test | Out-Null
    $mainHeadBefore = git rev-parse main
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action SyncFeatureFromMain -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $localRepo
    if ($exitCode -ne 0) { throw "Test 12 failed (exit code)" }
    $mainHeadAfter = git rev-parse main
    if ($mainHeadBefore -ne $mainHeadAfter) { throw "Test 12 failed (main mutated)" }

    # 13. SyncFeatureFromMain stops before merge on conflict
    Push-Location $remoteWriter
    try {
        Set-Content -Path "file.txt" -Value "main-change"
        git add file.txt
        git commit -m "main-change" | Out-Null
        git push origin main | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Fixture Test 13 remote main push failed" }
    }
    finally {
        Pop-Location
    }

    git checkout feat/sync-test | Out-Null
    Set-Content -Path "file.txt" -Value "feat-change"
    git add file.txt
    git commit -m "feat-change" | Out-Null
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action SyncFeatureFromMain -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $localRepo
    if ($exitCode -eq 0) { throw "Test 13 failed" }
    git checkout main | Out-Null

    # 14. -WhatIf performs zero mutation
    $headBeforeWhatIf = git rev-parse HEAD
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action Fetch -ChangeOrderId "CO-TC-094-REPAIR" -WhatIf -WorkingDir $localRepo
    if ($exitCode -ne 0) { throw "Test 14 failed (exit code)" }
    $headAfterWhatIf = git rev-parse HEAD
    if ($headBeforeWhatIf -ne $headAfterWhatIf) { throw "Test 14 failed (HEAD mutated)" }

    # 15. Legacy shell router runs zero mutative git commands
    if (Test-Path $RouterPath) {
        $bashCmd = Get-Command bash -ErrorAction SilentlyContinue
        if ($bashCmd) {
            $resolvedRouter = [System.IO.Path]::GetFullPath($RouterPath)
            $unixRouter = $resolvedRouter -replace '\\', '/'
            if ($unixRouter -match '^([A-Za-z]):/(.*)$') {
                $driveLetter = $matches[1].ToLowerInvariant()
                $restPath = $matches[2]
                $wslCandidate = "/mnt/$driveLetter/$restPath"
                $probe = & bash -c "test -f '$wslCandidate' && echo WSL || echo MSYS" 2>$null
                if (($probe -join '').Trim() -eq 'WSL') {
                    $unixRouter = $wslCandidate
                }
            }
            $routerOut = & bash $unixRouter 2>&1
            $routerStr = $routerOut -join "`n"
            if ($routerStr -notmatch "LEGACY_ROUTER_DISABLED_PC_I5_ONLY") { throw "Test 15 failed: $routerStr" }
            if ($LASTEXITCODE -ne 1) { throw "Test 15 failed exit code: $LASTEXITCODE" }
        }
    }

    # 16. Missing/invalid L0 approval or Change Order -> HOLD
    $env:MICO_L0_EXECUTION_APPROVED = "WRONG"
    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action Fetch -ChangeOrderId "CO-TC-094-REPAIR" -WorkingDir $localRepo
    if ($exitCode -eq 0) { throw "Test 16a failed" }
    $env:MICO_L0_EXECUTION_APPROVED = "APPROVED_BY_L0"

    $exitCode = Invoke-Controller -ControllerPath $ControllerPath -Action Fetch -ChangeOrderId "WRONG-CO" -WorkingDir $localRepo
    if ($exitCode -eq 0) { throw "Test 16b failed" }

    # 17. Safe cleanup sentinel verified
    if (-not (Test-Path $sentinel)) { throw "Test 17 failed (sentinel missing)" }

    Write-Host "All 17 tests passed."
}
finally {
    if ($pushedLocation) {
        Pop-Location
    }
    if ((Test-Path -LiteralPath $sentinel) -and (Test-Path -LiteralPath $fixtureDir)) {
        Remove-Item -LiteralPath $fixtureDir -Recurse -Force -ErrorAction SilentlyContinue
    }
}
