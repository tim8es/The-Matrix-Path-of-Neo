# Run from the repository root on Windows. Install only when explicitly requested.
[CmdletBinding()]
param([switch]$InstallCommon)
$ErrorActionPreference = 'Stop'
if ($InstallCommon) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { throw 'winget not found' }
    foreach ($id in @('Git.Git','Python.Python.3.12','BlenderFoundation.Blender','Gyan.FFmpeg')) {
        & winget install --id $id --exact --source winget
        if ($LASTEXITCODE -ne 0) { throw "winget failed for $id ($LASTEXITCODE); check installed state manually" }
    }
    Write-Host 'Restart terminal after installation to refresh PATH.'
}
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw 'Python not found on PATH' }
& python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
if (Test-Path 'local/tools.json') {
    & python -m tools.doctor --config local/tools.json
} else {
    & python -m tools.doctor
}
exit $LASTEXITCODE
