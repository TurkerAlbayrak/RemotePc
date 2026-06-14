@echo off
title Remote PC Agent
cd /d "%~dp0"

if not exist ".env" (
    echo [HATA] .env dosyasi bulunamadi!
    echo .env.example dosyasini .env olarak kopyalayip duzenleyin.
    pause
    exit /b 1
)

if not exist "venv" (
    echo Sanal ortam olusturuluyor...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

echo Remote PC Agent baslatiliyor...
python main.py
pause
