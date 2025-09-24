@echo off
REM open terminal and run in venv
call venv\Scripts\activate.bat
venv\Scripts\python.exe -m streamlit run app.py
pause
