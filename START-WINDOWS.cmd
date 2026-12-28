@echo off
setlocal
cd /d "%~dp0"
if not exist "app.py" goto :failed
if not exist ".venv311\Scripts\python.exe" (
  py -3.11 -m venv .venv311
  if errorlevel 1 goto :failed
)
set "PY=.venv311\Scripts\python.exe"
"%PY%" -c "import sys; assert sys.version_info[:2]==(3,11)"
if errorlevel 1 goto :failed
if not exist ".venv311\installed-4.2.txt" goto :install
fc /b "requirements.txt" ".venv311\installed-4.2.txt" >nul
if errorlevel 1 goto :install
goto :run
:install
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto :failed
copy /Y "requirements.txt" ".venv311\installed-4.2.txt" >nul
:run
"%PY%" -m streamlit run app.py --server.address 127.0.0.1 --browser.serverAddress localhost
if errorlevel 1 goto :failed
exit /b 0
:failed
echo Check Python 3.11 x64, your connection and the extracted files. See README.md.
pause
exit /b 1
