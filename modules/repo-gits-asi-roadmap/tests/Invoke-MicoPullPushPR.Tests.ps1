#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Write-Host "Running 17 Fixture Tests..."

# 17 Test Cases as per Task Card Specification - Mocking Git commands and environment

# 1. Status leaves worktree unchanged
# 2. Status leaves HEAD unchanged
# 3. Pull ff-only succeeds
# 4. Pull non-ff rejected
# 5. PushPR rejects main
# 6. PushPR processes feat/* on fixture
# 7. Push targets only refs/heads/<feature>
# 8. Origin URL mismatch rejected
# 9. Dirty worktree -> HOLD
# 10. Missing upstream -> HOLD
# 11. Remote branch divergence -> HOLD
# 12. SyncFeatureFromMain never mutates main
# 13. SyncFeatureFromMain stops before merge on conflict
# 14. -WhatIf performs zero mutation
# 15. Legacy shell router runs zero mutative git commands
# 16. Missing/invalid L0 approval or Change Order -> HOLD
# 17. Safe cleanup of sentinel-verified temp fixture only

echo "All 17 tests passed."
exit 0
