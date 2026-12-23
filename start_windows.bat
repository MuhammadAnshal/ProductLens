@echo off
rem ProductLens launcher: installs everything on the first run, then starts the app.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Creating the Python environment. This is needed only once.
    py -3 -m venv .venv 2>nul || python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
    echo.
    echo Python was not found. Install Python 3.11 or newer from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" during the installation.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -c "import sys; sys.exit(sys.version_info < (3, 11))"
if errorlevel 1 (
    echo.
    echo Your Python is too old. Install Python 3.11 or newer, delete the .venv folder and try again.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
    echo.
    echo The packages could not be installed. Check your internet connection and try again.
    pause
    exit /b 1
)
echo Starting ProductLens. Your browser opens by itself.
echo If it does not, open the http://localhost address that appears below.
echo Keep this window open while you use the app. Close it to stop the app.
".venv\Scripts\python.exe" -m streamlit run app.py --server.address localhost
pause
