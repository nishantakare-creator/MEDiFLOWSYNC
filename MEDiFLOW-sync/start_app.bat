@echo off
REM AI-Powered Patient Referral Management System - Quick Start
REM Double-click this file to start the application

echo ========================================
echo Patient Referral Management System
echo ========================================
echo.

REM Check if database is initialized
if not exist "database\referral_system.db" (
    echo Database not found. Initializing...
    python app\utils\init_data.py
    echo.
)

REM Start the application
echo Starting application...
echo.
echo The application will open in your browser at:
echo http://localhost:8501
echo.
echo Press Ctrl+C to stop the application
echo.

streamlit run app\main.py

pause
