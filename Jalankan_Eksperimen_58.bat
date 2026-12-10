@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" main.py --screen-runs 5 --confirm-runs 30 --generations 10 --seed 101 --output hasil/eksperimen_uas_58_ulang
) else (
  python main.py --screen-runs 5 --confirm-runs 30 --generations 10 --seed 101 --output hasil/eksperimen_uas_58_ulang
)
if errorlevel 1 echo Eksperimen gagal. Periksa Python dan dependensi requirements.txt.
pause
