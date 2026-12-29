param([Parameter(Mandatory=$true)][string]$ProjectsRoot)
$ErrorActionPreference = "Stop"
$tool = Join-Path $PSScriptRoot "flow.py"
$targets = Get-ChildItem -LiteralPath $ProjectsRoot -Directory | Where-Object {Test-Path -LiteralPath (Join-Path $_.FullName "01_原始需求.md")} | Select-Object -ExpandProperty FullName
if (@($targets).Count -ne 3) {throw "Expected exactly three project folders. Use flow.py install for individual projects."}
python $tool install @targets
$localStatus = $LASTEXITCODE
python $tool upstream
if ($LASTEXITCODE -or $localStatus) {throw 'Check failed entries above. Existing projects are not overwritten.'}
Write-Output "OK"
