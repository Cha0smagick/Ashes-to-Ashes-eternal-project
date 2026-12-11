@echo off
setlocal
cd /d "%~dp0"

if not exist "ASHES.EXE" (
  echo Falta ASHES.EXE en esta carpeta. Copia aqui el juego instalado.
  pause
  exit /b 1
)

set "ISO=%~dp0..\ashes_correct.iso"
if not exist "%ISO%" set "ISO=%~dp0ashes_correct.iso"
if not exist "%ISO%" (
  echo Falta ashes_correct.iso ^(ver README: como generarlo^).
  pause
  exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command "$v=Get-Volume -ErrorAction SilentlyContinue | Where-Object { $_.FileSystemLabel -eq 'ASHES' }; if(-not $v){ Mount-DiskImage -ImagePath '%ISO%' -ErrorAction SilentlyContinue | Out-Null; Start-Sleep -Milliseconds 1200 }"
start "" "ASHES.EXE"
