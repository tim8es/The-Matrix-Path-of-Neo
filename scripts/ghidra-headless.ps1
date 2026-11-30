# Ghidra headless read-only input analysis, with project output outside game directory.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Headless,
    [Parameter(Mandatory)][string]$Executable,
    [Parameter(Mandatory)][string]$ProjectDirectory,
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$ProjectName
)
$ErrorActionPreference = 'Stop'
$headlessPath = (Resolve-Path -LiteralPath $Headless).Path
$inputPath = (Resolve-Path -LiteralPath $Executable).Path
$projectPath = [IO.Path]::GetFullPath($ProjectDirectory)
$gameDir = [IO.Path]::GetDirectoryName($inputPath).TrimEnd('\') + '\'
if (($projectPath.TrimEnd('\') + '\').StartsWith($gameDir, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Project output must be outside input executable directory'
}
if (-not (Test-Path -LiteralPath $projectPath)) { New-Item -ItemType Directory -Path $projectPath | Out-Null }
if ((Test-Path (Join-Path $projectPath "$ProjectName.gpr")) -or (Test-Path (Join-Path $projectPath "$ProjectName.rep"))) {
    throw 'Use a fresh project name'
}
& $headlessPath $projectPath $ProjectName -import $inputPath -analysisTimeoutPerFile 600
exit $LASTEXITCODE
