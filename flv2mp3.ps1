param(
  [Parameter(Mandatory=$false, Position=0)]
  [string]$InputFile,

  [Parameter(Mandatory=$false)]
  [string]$OutputFile,

  [Parameter(Mandatory=$false)]
  [ValidatePattern('^\d+k$')]
  [string]$Bitrate = "192k"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# If no file provided, open file picker
if (-not $InputFile) {
    Add-Type -AssemblyName System.Windows.Forms
    $dialog = New-Object System.Windows.Forms.OpenFileDialog
    $dialog.Filter = "FLV files (*.flv)|*.flv"
    $dialog.Title = "Select FLV file to convert"

    if ($dialog.ShowDialog() -ne "OK") {
        Write-Host "No file selected. Exiting."
        exit 1
    }

    $InputFile = $dialog.FileName
}

# Resolve input
$in = Resolve-Path -LiteralPath $InputFile

if ([IO.Path]::GetExtension($in.Path).ToLower() -ne ".flv") {
    throw "Input must be a .flv file: $($in.Path)"
}

# Default output path
if (-not $OutputFile -or $OutputFile.Trim() -eq "") {
    $OutputFile = [IO.Path]::ChangeExtension($in.Path, ".mp3")
}

# Ensure ffmpeg exists
$ffmpeg = (Get-Command ffmpeg -ErrorAction Stop).Source

Write-Host "Input : $($in.Path)"
Write-Host "Output: $OutputFile"
Write-Host ""

# Run ffmpeg
& $ffmpeg -y -i $in.Path -vn -c:a libmp3lame -b:a $Bitrate $OutputFile

if ($LASTEXITCODE -ne 0) {
    throw "ffmpeg failed with exit code $LASTEXITCODE"
}

Write-Host "OK: Created $OutputFile"