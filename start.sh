#!/usr/bin/env bash
# ===== Dental WebApp Quick Start (macOS/Linux) =====

set -e

if ! command -v python3 >/dev/null 2>&1; then
  echo "[!] Python3 غير موجود. ثبّت Python3 أولاً."
  exit 1
fi

# 1) Create venv
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi

# 2) Activate
source venv/bin/activate

# 3) Upgrade pip
python -m pip install --upgrade pip

# 4) Install requirements
pip install -r requirements.txt

# 5) Copy .env if needed
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "[i] تم إنشاء .env - عدّل القيم كما تريد."
fi

# 6) Run
python app.py
