@echo off
rem ========================================================================
rem AI Gym Coach launcher. Run setup.bat once before using this file.
rem To stop the application close this window or double-click stop.bat.
rem RUN_NOBROWSER=1 keeps browser opening under the caller's control.
rem RUN_NOPAUSE=1 skips the final pause for scripted verification only.
rem ========================================================================
setlocal EnableExtensions
cd /d "%~dp0"

set "APP_NAME=AI Gym Coach"
set "SETUP_MARKER=%~dp0.setup-ok"
set "VENV=%~dp0.venv"

if not exist "%SETUP_MARKER%" goto :need_setup
if not exist "%VENV%\Scripts\activate.bat" goto :stale
if not exist "%~dp0frontend\dist\index.html" goto :stale

rem ---- free port: start from the documented port 8000, use the next free one if it is busy ----
set "PORT_WANTED=8000"
set "PORT=%PORT_WANTED%"
:findport
netstat -ano | findstr /R /C:":%PORT% .*LISTENING" >nul
if not errorlevel 1 (
    set /a PORT+=1
    if %PORT% LSS 8050 goto :findport
    echo.
    echo No free port was found between %PORT_WANTED% and 8049. Run stop.bat and try again.
    call :end_pause
    exit /b 1
)
if not "%PORT%"=="%PORT_WANTED%" (
    echo.
    echo Port %PORT_WANTED% is busy, so the application uses port %PORT% instead.
    echo To free port %PORT_WANTED% run stop.bat in the project that uses it.
)
set "APP_URL=http://127.0.0.1:%PORT%"

call "%VENV%\Scripts\activate.bat"
echo.
echo Starting %APP_NAME% at %APP_URL%
echo The backend key stays on this computer. Chat requests go to Gemini.
echo Keep this window open while you use the app.
echo To stop the application close this window or double-click stop.bat.
echo.
if "%RUN_NOBROWSER%"=="1" goto :start_app
start "" /b cmd /c "ping -n 4 127.0.0.1 >nul & start %APP_URL%"
echo The browser will open at %APP_URL% in a few seconds.

:start_app
set "STOP_WITH_WINDOW=1"
python -m uvicorn app.main:app --app-dir "%~dp0." --host 127.0.0.1 --port %PORT%
if errorlevel 1 goto :app_failed
call :end_pause
exit /b 0

:app_failed
echo.
echo The app stopped with an error.
echo Check app.log and setup.log in this folder for details.
call :end_pause
exit /b 1

:need_setup
echo.
echo Setup has not been completed yet.
echo Please run setup.bat first, wait for SETUP COMPLETE, then run this file again.
call :end_pause
exit /b 1

:stale
echo.
echo The setup record is stale or the web build is missing.
echo Please run setup.bat again.
call :end_pause
exit /b 1

:end_pause
if "%RUN_NOPAUSE%"=="1" goto :eof
echo.
pause
goto :eof
