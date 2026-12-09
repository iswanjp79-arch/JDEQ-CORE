[CmdletBinding()]
param([Parameter(Mandatory)][string]$DataPath,[string]$OutJson='')
$ErrorActionPreference='Stop'
$here=Split-Path -Parent $MyInvocation.MyCommand.Path
$py=Get-Command python -EA SilentlyContinue
if(-not $py){ throw 'python tidak tersedia' }
if(-not (Test-Path -LiteralPath $DataPath)){ throw "data tidak ada: $DataPath" }
$out=& $py.Source (Join-Path $here 'recovery_engine.py') --input $DataPath 2>&1
if($LASTEXITCODE -ne 0){ throw "engine exit $LASTEXITCODE" }
if($OutJson){ $out | Out-File -LiteralPath $OutJson -Encoding UTF8 }
$out
