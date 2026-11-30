# Capture the primary display explicitly after a short delay. Keep screenshots local.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Output,
    [ValidateRange(0,30)][int]$DelaySeconds = 3
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$path = [IO.Path]::GetFullPath($Output)
if ([IO.Path]::GetExtension($path) -ne '.bmp') { throw 'Output must be .bmp' }
if (Test-Path -LiteralPath $path) { throw 'Output already exists' }
$parent = [IO.Path]::GetDirectoryName($path)
if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
Start-Sleep -Seconds $DelaySeconds
$bounds = [Windows.Forms.Screen]::PrimaryScreen.Bounds
$bitmap = New-Object Drawing.Bitmap($bounds.Width, $bounds.Height, [Drawing.Imaging.PixelFormat]::Format24bppRgb)
$graphics = [Drawing.Graphics]::FromImage($bitmap)
try {
    $graphics.CopyFromScreen($bounds.Location, [Drawing.Point]::Empty, $bounds.Size)
    $stream = [IO.File]::Open($path,[IO.FileMode]::CreateNew)
    try { $bitmap.Save($stream,[Drawing.Imaging.ImageFormat]::Bmp) }
    finally { $stream.Dispose() }
} finally { $graphics.Dispose(); $bitmap.Dispose() }
Write-Output $path
