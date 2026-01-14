@echo off
REM Setup script for UI Test Case Generator

echo ========================================
echo UI Test Case Generator - Setup
echo ========================================
echo.

echo Step 1: Installing Python dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

echo Step 2: Installing Playwright browsers...
playwright install chromium
if %errorlevel% neq 0 (
    echo WARNING: Playwright browser installation failed
    echo You can still use HTML file analysis
)
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Run demo: python demo.py
echo 2. Analyze a URL: python main.py --url https://example.com
echo 3. Read the guide: USER_GUIDE.md
echo.
pause
