param(
  [Parameter(Mandatory = $true)]
  [string]$InputHtml,

  [Parameter(Mandatory = $false)]
  [string]$OutputPdf,

  [Parameter(Mandatory = $false)]
  [switch]$SkipAtsCheck,

  [Parameter(Mandatory = $false)]
  [string]$Keywords
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $InputHtml)) {
  Write-Error "No se encontró el archivo HTML de entrada: $InputHtml"
  exit 1
}

$resolvedHtml = (Resolve-Path -LiteralPath $InputHtml).Path
if ([string]::IsNullOrWhiteSpace($OutputPdf)) {
  $OutputPdf = [System.IO.Path]::ChangeExtension($resolvedHtml, ".pdf")
} else {
  $parentDir = Split-Path -Parent $OutputPdf
  if (-not [string]::IsNullOrWhiteSpace($parentDir) -and -not (Test-Path -LiteralPath $parentDir)) {
    New-Item -ItemType Directory -Force -Path $parentDir | Out-Null
  }
  $OutputPdf = [System.IO.Path]::GetFullPath($OutputPdf)
}

$browserCandidates = @(
  "${env:ProgramFiles}\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
  "${env:LOCALAPPDATA}\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
  "${env:ProgramFiles}\Microsoft\Edge\Application\msedge.exe",
  "${env:ProgramFiles}\Chromium\Application\chrome.exe"
)

$browser = $browserCandidates | Where-Object { -not [string]::IsNullOrWhiteSpace($_) -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
if (-not $browser) {
  Write-Error "No se encontró Google Chrome, Chromium ni Microsoft Edge para exportar el PDF."
  exit 1
}

$fileUri = ([System.Uri]$resolvedHtml).AbsoluteUri

# Cita interna obligatoria: evita que rutas con espacios rompan --print-to-pdf en modo headless.
$args = @(
  "--headless=new",
  "--disable-gpu",
  "--no-sandbox",
  "--no-pdf-header-footer",
  "`"--print-to-pdf=$OutputPdf`"",
  "`"$fileUri`""
)

$proc = Start-Process -FilePath $browser -ArgumentList $args -Wait -NoNewWindow -PassThru
if ($proc.ExitCode -ne 0) {
  Write-Error "El navegador falló al exportar el PDF (código $($proc.ExitCode))."
  exit $proc.ExitCode
}

if (-not (Test-Path -LiteralPath $OutputPdf) -or (Get-Item -LiteralPath $OutputPdf).Length -eq 0) {
  Write-Error "El PDF no se generó o está vacío: $OutputPdf"
  exit 1
}

Write-Output "PDF generado correctamente: $OutputPdf ($((Get-Item -LiteralPath $OutputPdf).Length) bytes)"

if (-not $SkipAtsCheck) {
  $validator = Join-Path $PSScriptRoot "validar-ats.py"
  if (Test-Path -LiteralPath $validator) {
    $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonCmd) {
      $pythonCmd = Get-Command py -ErrorAction SilentlyContinue
    }
    if ($pythonCmd) {
      $pyArgs = @($validator, $OutputPdf)
      if (-not [string]::IsNullOrWhiteSpace($Keywords)) {
        $pyArgs += @("--keywords", $Keywords)
      }
      Write-Output "Ejecutando validación ATS..."
      & $pythonCmd.Source @pyArgs
      if ($LASTEXITCODE -ne 0) {
        Write-Error "La validación ATS detectó errores críticos (FAIL)."
        exit $LASTEXITCODE
      }
    } else {
      Write-Warning "Python no está disponible en PATH; se omite la validación ATS automática."
    }
  }
}

exit 0
