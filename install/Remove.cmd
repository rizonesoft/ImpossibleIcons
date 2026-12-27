@echo off
if not exist "%~dp0windows.ps1" (
  echo Extract the whole folder of the download first, then start Remove.cmd there.
  pause
  exit /b 1
)
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0windows.ps1" -Remove -Wait
exit /b %ERRORLEVEL%
