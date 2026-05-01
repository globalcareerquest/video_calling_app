@echo off
REM Start ngrok for HTTPS camera access on mobile
REM ngrok is located at C:\ngrok\ngrok.exe

echo ========================================
echo Starting ngrok for Streamlit
echo ========================================
echo.

REM Check if ngrok exists at known location
if exist "C:\ngrok\ngrok.exe" (
    echo [OK] ngrok found at C:\ngrok\ngrok.exe
    set NGROK_PATH=C:\ngrok\ngrok.exe
) else (
    echo [ERROR] ngrok not found at C:\ngrok\ngrok.exe
    echo.
    echo Please check if ngrok is installed or update the path in this script.
    echo.
    pause
    exit /b 1
)

echo.

REM Check if auth token is configured
"%NGROK_PATH%" config check >nul 2>&1
if errorlevel 1 (
    echo [WARN] ngrok auth token not configured!
    echo.
    echo To configure:
    echo 1. Sign up at: https://dashboard.ngrok.com/signup
    echo 2. Get token from: https://dashboard.ngrok.com/get-started/your-authtoken
    echo 3. Run: "%NGROK_PATH%" config add-authtoken YOUR_TOKEN
    echo.
    echo Press any key to continue anyway (may not work without token)...
    pause >nul
) else (
    echo [OK] ngrok is configured
)

echo.
echo ========================================
echo Starting ngrok tunnel on port 8501...
echo ========================================
echo.
echo IMPORTANT: Use the HTTPS URL shown below on your mobile!
echo Example: https://abc123.ngrok-free.app
echo.
echo Make sure Streamlit is running on port 8501 first!
echo.
echo ========================================
echo.

"%NGROK_PATH%" http 8501

pause

