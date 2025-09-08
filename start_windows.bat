@echo off
REM ===== Dental WebApp Quick Start (Windows) =====
setlocal enabledelayedexpansion

REM 1) Check Python
python --version >NUL 2>&1
IF ERRORLEVEL 1 (
  echo [!] Python غير موجود. حمّله من https://www.python.org/downloads/ وثبّت مع خيار "Add Python to PATH".
  pause
  exit /b 1
)

REM 2) Create venv
if not exist venv (
  python -m venv venv
)

REM 3) Activate venv
call venv\Scripts\activate

REM 4) Upgrade pip
python -m pip install --upgrade pip

REM 5) Install requirements
pip install -r requirements.txt

REM 6) Copy .env.example to .env if not exists
if not exist .env (
  copy .env.example .env >NUL
  echo [i] تم إنشاء ملف .env - يمكنك تعديل كلمة السر والسرّ لاحقًا.
)

REM 7) Run app
python app.py
