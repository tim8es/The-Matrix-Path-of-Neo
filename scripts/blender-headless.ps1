# Explicitly run a reviewed local Blender Python script, in background mode.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Blender,
    [Parameter(Mandatory)][string]$Script,
    [string[]]$ScriptArgs = @()
)
$ErrorActionPreference = 'Stop'
$exe = (Resolve-Path -LiteralPath $Blender).Path
$scriptPath = (Resolve-Path -LiteralPath $Script).Path
if ([IO.Path]::GetExtension($scriptPath) -ne '.py') { throw 'Expected Python script' }
& $exe --background --factory-startup --disable-autoexec --python-exit-code 1 --python $scriptPath -- @ScriptArgs
exit $LASTEXITCODE
