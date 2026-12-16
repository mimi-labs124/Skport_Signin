@echo off
setlocal
cd /d "%~dp0"
set "VENV_PY=.venv\Scripts\python.exe"

if exist ".\skport_signin.exe" (
  ".\skport_signin.exe" capture-session %*
) else (
  call :has_working_venv
  if not errorlevel 1 (
    "%VENV_PY%" -m skport_signin capture-session %*
  ) else (
    where py >nul 2>nul
    if errorlevel 1 (
      python -m skport_signin capture-session %*
    ) else (
      py -3 -m skport_signin capture-session %*
    )
  )
)
set "EXIT_CODE=%ERRORLEVEL%"
pause
endlocal & exit /b %EXIT_CODE%

:has_working_venv
if not exist "%VENV_PY%" exit /b 1
"%VENV_PY%" -c "import sys" >nul 2>nul
exit /b %ERRORLEVEL%
