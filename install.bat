@echo off
setlocal enabledelayedexpansion

REM --- PostMind Automated Installation Script ---
REM This script will set up your environment, install Ollama and a recommended LLM,
REM and launch the PostMind Streamlit application.

set "LOG_FILE=install_log.txt"
set "ERROR_OCCURRED=false"

:INIT
REM Clear previous log file (if any) to prevent file access issues
del "%LOG_FILE%" >NUL 2>&1
echo PostMind Setup: Starting automated installation...
echo [INFO] Starting PostMind installation at %DATE% %TIME% > "%LOG_FILE%"

:CHECK_PYTHON
echo [1/5] Checking Python installation...
python -c "import sys; exit(not (sys.version_info.major == 3 and sys.version_info.minor >= 9))" >NUL 2>&1
if %errorlevel% NEQ 0 (
    echo     Python 3.9+ not found. Attempting to install Python via Winget...
    echo [INFO] Python 3.9+ not found. Attempting to install via Winget. >> "%LOG_FILE%"
    winget install Python.Python.3.9 --silent --accept-package-agreements --accept-source-agreements >NUL 2>>"%LOG_FILE%"
    if %errorlevel% NEQ 0 (
        echo [ERROR] Python 3.9+ installation via Winget failed or Winget not found. >> "%LOG_FILE%"
        echo     Winget installation failed or Winget not found. Please install Python 3.9+ manually:
        echo     https://www.python.org/downloads/
        echo     After installation, please restart this script.
        set "ERROR_OCCURRED=true"
        goto :FINAL_EXIT
    )
    echo     Python 3.9+ installed successfully.
    echo [INFO] Python 3.9+ installed successfully via Winget. >> "%LOG_FILE%"
    REM Verify Python installation and restart script (or advise manual PATH update if needed)
    timeout /t 5 /nobreak >NUL
    python -c "import sys; exit(not (sys.version_info.major == 3 and sys.version_info.minor >= 9))" >NUL 2>&1
    if %errorlevel% NEQ 0 (
        echo [ERROR] Python verification failed after installation. Please check PATH. >> "%LOG_FILE%"
        echo     Python was installed, but it's not accessible in PATH. Please add Python to your PATH and restart.
        set "ERROR_OCCURRED=true"
        goto :FINAL_EXIT
    )
)
echo     Python 3.9+ detected.
echo [INFO] Python 3.9+ detected. >> "%LOG_FILE%"

:SETUP_PYTHON_VENV
echo [2/5] Setting up Python virtual environment and dependencies...
if not exist "venv\Scripts\activate.bat" (
    python -m venv venv >NUL 2>>"%LOG_FILE%"
    echo [INFO] Virtual environment created. >> "%LOG_FILE%"
) else (
    echo     Virtual environment already exists.
    echo [INFO] Virtual environment already exists. >> "%LOG_FILE%"
)
call venv\Scripts\activate.bat >NUL 2>>"%LOG_FILE%"

REM Install/Upgrade pip and install requirements silently
venv\Scripts\python.exe -m pip install --upgrade pip >NUL 2>>"%LOG_FILE%"
venv\Scripts\python.exe -m pip install -r requirements.txt >NUL 2>>"%LOG_FILE%"
if %errorlevel% NEQ 0 (
    echo [ERROR] Failed to install Python dependencies. Check %LOG_FILE% for details. >> "%LOG_FILE%"
    echo     Failed to install Python dependencies. Please check "%LOG_FILE%" and troubleshoot manually.
    set "ERROR_OCCURRED=true"
    goto :FINAL_EXIT
)
echo     Python dependencies installed.
echo [INFO] Python dependencies installed. >> "%LOG_FILE%"

:DETECT_SYSTEM_AND_MODEL
echo [3/5] Detecting system specifications and recommending Ollama model...
REM Run detect_system.py and capture the selected model
for /f "delims=" %%a in ('venv\Scripts\python.exe detect_system.py') do (
    set "MODEL_TO_PULL=%%a"
)

REM Display detected info and selected model
echo     Recommended Ollama model: !MODEL_TO_PULL!
echo [INFO] Recommended Ollama model: !MODEL_TO_PULL! >> "%LOG_FILE%"

REM Note: Full system info will be displayed by the Streamlit app itself.
REM The warning for low RAM is also handled by app.py based on detect_system.py output
REM set /a RAM_GB_INT=!RAM_GB!
REM if !RAM_GB_INT! LSS 8 (
REM    echo [WARNING] Low RAM (!RAM_GB!GB). Using lightweight model for stability. >> "%LOG_FILE%"
REM    echo     Warning: Low RAM (!RAM_GB!GB). Switching to lightweight model for stability.
REM )

:INSTALL_OLLAMA
echo [4/5] Checking and installing Ollama...
where ollama >NUL 2>&1
if %errorlevel% NEQ 0 (
    echo     Ollama not found. Installing Ollama...
    echo [INFO] Ollama not found. Downloading and installing. >> "%LOG_FILE%"
    powershell -Command "Invoke-WebRequest -Uri https://ollama.com/download/ollama-windows-amd64.zip -OutFile ollama.zip -ErrorAction Stop" >NUL 2>>"%LOG_FILE%"
    if %errorlevel% NEQ 0 (
        echo [ERROR] Failed to download Ollama. Check internet connection and %LOG_FILE%. >> "%LOG_FILE%"
        echo     Failed to download Ollama. Please check your internet connection and "%LOG_FILE%".
        set "ERROR_OCCURRED=true"
        goto :FINAL_EXIT
    )
    powershell -Command "Expand-Archive -Path ollama.zip -DestinationPath .\ollam-installer -Force -ErrorAction Stop" >NUL 2>>"%LOG_FILE%"
    if %errorlevel% NEQ 0 (
        echo [ERROR] Failed to extract Ollama installer. Check %LOG_FILE%. >> "%LOG_FILE%"
        echo     Failed to extract Ollama installer. Please check "%LOG_FILE%".
        set "ERROR_OCCURRED=true"
        goto :FINAL_EXIT
    )
    
    REM Find the .exe installer and run it silently
    for /r .\ollam-installer %%f in (*.exe) do (
        echo [INFO] Running Ollama installer: "%%f" >> "%LOG_FILE%"
        start "" /wait "%%f" /S >NUL 2>>"%LOG_FILE%"
        if %errorlevel% NEQ 0 (
            echo [ERROR] Ollama silent installation failed. Check %LOG_FILE%. >> "%LOG_FILE%"
            echo     Ollama installation failed. Please check "%LOG_FILE%" and install manually from ollama.com/download.
            set "ERROR_OCCURRED=true"
            goto :FINAL_EXIT
        )
        goto :OLLAMA_INSTALL_DONE
    )
    echo [ERROR] Ollama installer executable not found in extracted files. >> "%LOG_FILE%"
    echo     Ollama installer not found. Please install manually from ollama.com/download.
    set "ERROR_OCCURRED=true"
    goto :FINAL_EXIT

    :OLLAMA_INSTALL_DONE
    del ollama.zip >NUL 2>>"%LOG_FILE%"
    rmdir /s /q .\ollam-installer >NUL 2>>"%LOG_FILE%"
    echo     Ollama installed. Waiting for service to start...
    echo [INFO] Ollama installed. Waiting for service. >> "%LOG_FILE%"
    REM Give Ollama service time to start
    timeout /t 10 /nobreak >NUL
) else (
    echo     Ollama is already installed.
    echo [INFO] Ollama already installed. >> "%LOG_FILE%"
)

:PULL_OLLAMA_MODEL
echo     Pulling Ollama model: !MODEL_TO_PULL!...
ollama list | findstr /i "!MODEL_TO_PULL!" >NUL 2>&1
if %errorlevel% NEQ 0 (
    echo [INFO] Pulling model: !MODEL_TO_PULL! >> "%LOG_FILE%"
    ollama pull !MODEL_TO_PULL! >NUL 2>>"%LOG_FILE%"
    if %errorlevel% NEQ 0 (
        echo [ERROR] Failed to pull Ollama model !MODEL_TO_PULL!. Check %LOG_FILE%. >> "%LOG_FILE%"
        echo     Failed to pull Ollama model "!MODEL_TO_PULL!". Please check your Ollama server status and "%LOG_FILE%".
        set "ERROR_OCCURRED=true"
        goto :FINAL_EXIT
    )
    echo     Model !MODEL_TO_PULL! pulled successfully.
    echo [INFO] Model !MODEL_TO_PULL! pulled successfully. >> "%LOG_FILE%"
) else (
    echo     Model !MODEL_TO_PULL! already pulled.
    echo [INFO] Model !MODEL_TO_PULL! already pulled. >> "%LOG_FILE%"
)

:LAUNCH_APP
echo [5/5] Launching PostMind application...
echo [INFO] Launching Streamlit app. >> "%LOG_FILE%"
start "PostMind Streamlit App" venv\Scripts\python.exe -m streamlit run app.py --server.headless true --server.port 8501 --browser.gatherUsageStats false -- --force-model !MODEL_TO_PULL! >NUL 2>>"%LOG_FILE%"

echo PostMind installation and launch complete! Check your browser for the application.
goto :FINAL_EXIT


:FINAL_EXIT
if "!ERROR_OCCURRED!"=="true" (
    echo.
    echo ==========================================
    echo  !!! POSTMIND INSTALLATION FAILED !!!
    echo ==========================================
    echo Please review the messages above and the '%LOG_FILE%' for details.
) else (
    echo.
    echo ==========================================
    echo   POSTMIND INSTALLATION SUCCESSFUL!
    echo ==========================================
    echo The PostMind application should now be running in your browser.
)
echo Press any key to close this window.
pause

