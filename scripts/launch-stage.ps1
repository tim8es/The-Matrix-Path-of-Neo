# Launch only an explicitly selected staged installation. No gameplay automation.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Stage,
    [ValidateSet('Matrix3.exe','Matrix3-10.exe')][string]$Executable = 'Matrix3.exe',
    [switch]$Wait
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $Stage).Path
if (Test-Path -LiteralPath (Join-Path $root '.pon-stage-incomplete')) { throw 'Incomplete stage' }
$exe = Join-Path $root $Executable
if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) { throw 'Executable not found' }
if ((Get-Item -LiteralPath $exe).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Linked executable' }
$process = Start-Process -FilePath $exe -WorkingDirectory $root -PassThru
Write-Output $process.Id
if ($Wait) { $process.WaitForExit(); exit $process.ExitCode }
