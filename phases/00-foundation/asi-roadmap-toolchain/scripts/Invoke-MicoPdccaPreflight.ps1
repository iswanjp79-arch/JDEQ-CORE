# [MICO-JDEQ] PDCCA Preflight Read-Only Audit
$ErrorActionPreference = "Stop"
Write-Host "=== MICO-JDEQ PREFLIGHT AUDIT ===" -ForegroundColor Cyan
Write-Host "Timestamp : $(Get-Date -Format 'yyyy-MM-ddTHH:mm:ssZ')"
Write-Host "OS        : $([System.Environment]::OSVersion.VersionString)"
Write-Host "PSVersion : $($PSVersionTable.PSVersion.ToString())"
Write-Host "CPU Cores : $((Get-CimInstance Win32_Processor | Measure-Object -Property NumberOfCores -Sum).Sum)"
Write-Host "RAM (GB)  : $([math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 2))"
Write-Host "Disk Free : $([math]::Round((Get-PSDrive -Name C).Free / 1GB, 2)) GB"
Write-Host "Git Branch: $(git branch --show-current)"
Write-Host "Status    : READY" -ForegroundColor Green