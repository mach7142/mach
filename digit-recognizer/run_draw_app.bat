@echo off
rem Double-click this file in Windows Explorer to start the drawing app.
rem First run: creates a virtual environment (.venv) and installs the
rem packages (about 200 MB, a few minutes). Later runs start immediately.
setlocal
chcp 65001 > nul
cd /d "%~dp0"

if exist ".venv\Scripts\pythonw.exe" goto launch

rem ---- Find a Python interpreter ----
rem Order: Python launcher, Anaconda, Miniconda, python on PATH.
set "PY="
where py > nul 2>&1
if not errorlevel 1 (
    set "PY=py -3"
    goto found
)
if exist "%USERPROFILE%\anaconda3\python.exe" (
    set "PY="%USERPROFILE%\anaconda3\python.exe""
    goto found
)
if exist "%USERPROFILE%\miniconda3\python.exe" (
    set "PY="%USERPROFILE%\miniconda3\python.exe""
    goto found
)
python --version > nul 2>&1
if not errorlevel 1 (
    set "PY=python"
    goto found
)
echo Python was not found. Install it from https://www.python.org/downloads/
echo and check "Add python.exe to PATH" during installation.
pause
exit /b 1

:found
echo First run: setting up the environment. This takes a few minutes...
%PY% -m venv .venv || goto fail
".venv\Scripts\python.exe" -m pip install --upgrade pip || goto fail
rem CPU-only PyTorch is much smaller than the default GPU build.
".venv\Scripts\python.exe" -m pip install torch --index-url https://download.pytorch.org/whl/cpu || goto fail
".venv\Scripts\python.exe" -m pip install numpy pillow || goto fail
echo Setup complete.

:launch
rem pythonw.exe runs the app without leaving a console window open.
start "" ".venv\Scripts\pythonw.exe" draw_app.py
exit /b 0

:fail
echo Setup failed. See the messages above.
if exist ".venv" rmdir /s /q ".venv"
pause
exit /b 1
