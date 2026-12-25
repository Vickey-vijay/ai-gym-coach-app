@echo off
rem ========================================================================
rem AI Gym Coach setup. Double-click once after cloning the repository.
rem Optional: setup.bat --reset rebuilds the local environments and frontend.
rem SETUP_NOPAUSE=1 skips the final pause for scripted verification only.
rem ========================================================================
setlocal EnableExtensions
cd /d "%~dp0"

set "APP_NAME=AI Gym Coach"
set "MIN_PY_MAJOR=3"
set "MIN_PY_MINOR=11"
set "MIN_NODE_MAJOR=20"
set "MIN_NODE_MINOR=19"
set "LOG=%~dp0setup.log"
set "MARKER=%~dp0.setup-ok"
set "VENV=%~dp0.venv"
set "FRONTEND=%~dp0frontend"
set "PY="
set "PYVER="
set "NODEVER="
set "PM="
set "REPO_ROOT="
set "ENV_FILE="
set "ENV_EXAMPLE="
set "RESET=0"
set "FAIL_WHAT="
set "FAIL_FIX="

for %%A in (%*) do if /i "%%A"=="--reset" set "RESET=1"
for %%I in ("%~dp0..\..") do set "REPO_ROOT=%%~fI"
set "ENV_FILE=%REPO_ROOT%\.env"
set "ENV_EXAMPLE=%REPO_ROOT%\.env.example"

> "%LOG%" echo %APP_NAME% setup log
>> "%LOG%" echo Started: %date% %time%
>> "%LOG%" echo Project folder: %~dp0
>> "%LOG%" echo Repository environment file: %ENV_FILE%
call :say "%APP_NAME% - setup"
call :say "Details are written to setup.log in this folder."
call :say ""
if "%RESET%"=="1" call :do_reset

call :say "Step 1 of 6: looking for Python 3.11 or newer..."
call :find_python
if not defined PY goto :no_python
call :check_python_version
if errorlevel 1 goto :fail

call :say "Step 2 of 6: looking for Node.js 20.19 or newer..."
call :check_node
if errorlevel 1 goto :fail

call :say "Step 3 of 6: preparing the Python environment..."
call :make_venv
if errorlevel 1 goto :fail

call :say "Step 4 of 6: installing Python packages..."
call :pip_install
if errorlevel 1 goto :fail

call :say "Step 5 of 6: installing frontend packages..."
call :find_package_manager
if errorlevel 1 goto :fail
call :frontend_install
if errorlevel 1 goto :fail

call :say "Step 6 of 6: building the web page and checking the Gemini key..."
call :frontend_build
if errorlevel 1 goto :fail
call :check_env
if errorlevel 1 goto :fail

> "%MARKER%" echo PYTHON=%PYVER%
>> "%MARKER%" echo NODE=%NODEVER%
>> "%MARKER%" echo COMPLETED=%date% %time%
call :say ""
call :say "SETUP COMPLETE."
call :say "Next step: double-click run.bat"
call :end_pause
exit /b 0

:no_python
set "FAIL_WHAT=Python 3.11 or newer was not found."
set "FAIL_FIX=Install Python 3.11 or newer from https://www.python.org/downloads, tick Add python.exe to PATH, close this window, then run setup.bat again."
goto :fail

:fail
if exist "%MARKER%" del "%MARKER%" >nul 2>nul
call :say ""
call :say "SETUP FAILED."
call :say "What failed: %FAIL_WHAT%"
call :say "How to fix:  %FAIL_FIX%"
call :say "Full details are in setup.log."
call :end_pause
exit /b 1

:say
echo.%~1
>> "%LOG%" echo [%time%] %~1
goto :eof

:end_pause
if "%SETUP_NOPAUSE%"=="1" goto :eof
echo.
pause
goto :eof

:find_python
where py >nul 2>nul
if errorlevel 1 goto :fp_python
rem Prefer a standard (not free-threaded) Python 3.11 to 3.13, then any Python 3.
for %%V in (3.12 3.13 3.11) do (
  if not defined PY (
    py -%%V -c "import sys" >nul 2>nul
    if not errorlevel 1 set "PY=py -%%V"
  )
)
if defined PY goto :eof
py -3 -c "import sys" >nul 2>nul
if errorlevel 1 goto :fp_python
set "PY=py -3"
goto :eof
:fp_python
where python >nul 2>nul
if errorlevel 1 goto :eof
python -c "import sys" >nul 2>nul
if errorlevel 1 goto :eof
set "PY=python"
goto :eof

:check_python_version
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (%MIN_PY_MAJOR%,%MIN_PY_MINOR%) else 1)" >nul 2>nul
if errorlevel 1 goto :cp_old
for /f "delims=" %%V in ('%PY% -c "import sys; print(sys.version.split()[0])"') do set "PYVER=%%V"
call :say "  Found Python %PYVER%"
exit /b 0
:cp_old
for /f "delims=" %%V in ('%PY% -c "import sys; print(sys.version.split()[0])"') do set "PYVER=%%V"
set "FAIL_WHAT=Python %PYVER% is too old."
set "FAIL_FIX=Install Python 3.11 or newer from https://www.python.org/downloads, tick Add python.exe to PATH, then run setup.bat again."
exit /b 1

:check_node
where node >nul 2>nul
if errorlevel 1 goto :cn_missing
for /f "delims=" %%V in ('node -p "process.versions.node"') do set "NODEVER=%%V"
for /f "tokens=1,2 delims=." %%A in ("%NODEVER%") do set "NODE_MAJOR=%%A"&set "NODE_MINOR=%%B"
if %NODE_MAJOR% lss %MIN_NODE_MAJOR% goto :cn_old
if %NODE_MAJOR% equ %MIN_NODE_MAJOR% if %NODE_MINOR% lss %MIN_NODE_MINOR% goto :cn_old
call :say "  Found Node.js %NODEVER%"
exit /b 0
:cn_missing
set "FAIL_WHAT=Node.js was not found."
set "FAIL_FIX=Install Node.js 20.19 or newer from https://nodejs.org, close this window, then run setup.bat again."
exit /b 1
:cn_old
set "FAIL_WHAT=Node.js %NODEVER% is too old."
set "FAIL_FIX=Install Node.js 20.19 or newer from https://nodejs.org, close this window, then run setup.bat again."
exit /b 1

:make_venv
if exist "%VENV%\Scripts\python.exe" goto :mv_have
call :say "  Creating .venv..."
%PY% -m venv "%VENV%" >> "%LOG%" 2>&1
if errorlevel 1 goto :mv_fail
exit /b 0
:mv_have
call :say "  .venv already exists."
exit /b 0
:mv_fail
set "FAIL_WHAT=Could not create the Python environment."
set "FAIL_FIX=Run setup.bat --reset to rebuild it. If it keeps failing, reinstall Python 3.11 or newer."
exit /b 1

:pip_install
set /a TRY=0
:pi_try
set /a TRY+=1
call :say "  pip install (try %TRY% of 3)..."
"%VENV%\Scripts\python.exe" -m pip install -r "%~dp0requirements.txt" >> "%LOG%" 2>&1
if not errorlevel 1 goto :pi_ok
if %TRY% lss 3 goto :pi_wait
set "FAIL_WHAT=Installing Python packages failed after 3 tries."
set "FAIL_FIX=Check your internet connection, then run setup.bat again. If it keeps failing, run setup.bat --reset."
exit /b 1
:pi_wait
call :say "  Network install failed. Retrying in 5 seconds..."
ping -n 6 127.0.0.1 >nul
goto :pi_try
:pi_ok
call :say "  Python packages installed."
exit /b 0

:find_package_manager
where pnpm >nul 2>nul
if not errorlevel 1 set "PM=pnpm"
if defined PM goto :pm_found
where npm >nul 2>nul
if not errorlevel 1 set "PM=npm"
if defined PM goto :pm_found
set "FAIL_WHAT=Neither pnpm nor npm was found."
set "FAIL_FIX=Install Node.js 20.19 or newer from https://nodejs.org, which includes npm, then run setup.bat again."
exit /b 1
:pm_found
call :say "  Using %PM% for the React dependencies."
exit /b 0

:frontend_install
set /a TRY=0
:fi_try
set /a TRY+=1
call :say "  Frontend install (try %TRY% of 3)..."
if /i "%PM%"=="pnpm" goto :fi_pnpm
pushd "%FRONTEND%"
call npm install --no-audit --no-fund >> "%LOG%" 2>&1
set "INSTALL_CODE=%ERRORLEVEL%"
popd
if "%INSTALL_CODE%"=="0" goto :fi_ok
goto :fi_retry
:fi_pnpm
pushd "%FRONTEND%"
if exist pnpm-lock.yaml call pnpm install --frozen-lockfile >> "%LOG%" 2>&1
if not exist pnpm-lock.yaml call pnpm install --no-frozen-lockfile >> "%LOG%" 2>&1
set "INSTALL_CODE=%ERRORLEVEL%"
popd
if "%INSTALL_CODE%"=="0" goto :fi_ok
:fi_retry
if %TRY% lss 3 goto :fi_wait
set "FAIL_WHAT=Installing the React packages failed after 3 tries."
set "FAIL_FIX=Check your internet connection and run setup.bat again. If it keeps failing, run setup.bat --reset."
exit /b 1
:fi_wait
call :say "  Network install failed. Retrying in 5 seconds..."
ping -n 6 127.0.0.1 >nul
goto :fi_try
:fi_ok
call :say "  Frontend packages installed."
exit /b 0

:frontend_build
pushd "%FRONTEND%"
if /i "%PM%"=="pnpm" call pnpm run build >> "%LOG%" 2>&1
if /i not "%PM%"=="pnpm" call npm run build >> "%LOG%" 2>&1
set "BUILD_CODE=%ERRORLEVEL%"
popd
if "%BUILD_CODE%"=="0" goto :fb_ok
set "FAIL_WHAT=The React build failed."
set "FAIL_FIX=Check setup.log for the build error and run setup.bat again."
exit /b 1
:fb_ok
call :say "  Web page built."
exit /b 0

:check_env
if not exist "%ENV_FILE%" goto :ce_create
 goto :ce_check
:ce_create
if not exist "%ENV_EXAMPLE%" goto :ce_no_example
copy "%ENV_EXAMPLE%" "%ENV_FILE%" >nul
call :say "  Created the key file from .env.example. Its location is: %ENV_FILE%"
:ce_check
findstr /b /r /c:"GEMINI_API_KEY=." "%ENV_FILE%" >nul 2>nul
if errorlevel 1 goto :ce_missing_key
call :say "  Gemini API key is present."
exit /b 0
:ce_no_example
set "FAIL_WHAT=The root .env file and .env.example were not found."
set "FAIL_FIX=Restore .env.example at the repository root, copy it to .env, add GEMINI_API_KEY, and run setup.bat again."
exit /b 1
:ce_missing_key
set "FAIL_WHAT=GEMINI_API_KEY is missing or empty in the key file: %ENV_FILE%"
set "FAIL_FIX=Open that .env file (in the repository root folder, the one that holds README.md) in Notepad, paste your Gemini API key after GEMINI_API_KEY=, save it, then run setup.bat again."
exit /b 1

:do_reset
call :say "Reset requested: removing this project's .venv, frontend node_modules, build output, and setup marker..."
if exist "%VENV%" rmdir /s /q "%VENV%"
if exist "%FRONTEND%\node_modules" rmdir /s /q "%FRONTEND%\node_modules"
if exist "%FRONTEND%\dist" rmdir /s /q "%FRONTEND%\dist"
if exist "%MARKER%" del "%MARKER%"
call :say "  Local project environments removed."
call :say ""
goto :eof