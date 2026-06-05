param(
    [switch]$Clean
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $Python = "python"
}

& $Python -m pip install -r requirements.txt
& $Python -m build_tools.create_windows_icon

if ($Clean) {
    if (Test-Path "build") {
        Remove-Item "build" -Recurse -Force
    }
    if (Test-Path "dist") {
        Remove-Item "dist" -Recurse -Force
    }
}

& $Python -m PyInstaller --clean pdf_document_enhancer.spec

Write-Host ""
Write-Host "Build complete: dist\PDFDocumentEnhancement\PDFDocumentEnhancement.exe"
