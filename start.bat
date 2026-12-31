@echo off
setlocal
cd /d "%~dp0" || exit /b 1
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto check
py -3 -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if errorlevel 1 goto fallback
py -3 -m venv .venv || goto fail
goto check
:fallback
python -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>&1
if errorlevel 1 goto missing
python -m venv .venv || goto fail
:check
"%PY%" -c "import sys; sys.exit(sys.version_info < (3,10))" || goto missing
"%PY%" -c "import matplotlib.pyplot" >nul 2>&1
if not errorlevel 1 goto run
"%PY%" -m pip install -r requirements.txt || goto fail
:run
"%PY%" main.py
if errorlevel 1 goto fail
exit /b 0
:missing
echo Cần Python 3.10 trở lên. Kiểm tra Python và môi trường .venv.
pause
exit /b 1
:fail
echo Không thể chạy Lab03. Kiểm tra lỗi phía trên và mạng khi cài Matplotlib lần đầu.
pause
exit /b 1
