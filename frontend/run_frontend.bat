@echo off
REM Windows batch script to run Streamlit frontend

echo ========================================
echo Starting Streamlit Frontend
echo ========================================
echo.

REM Check if streamlit is installed
python -c "import streamlit" 2>nul
if errorlevel 1 (
    echo [ERROR] Streamlit not installed!
    echo Installing dependencies...
    pip install -r frontend/requirements.txt
)

echo.
echo Starting Streamlit on http://localhost:8501
echo.
echo To access from mobile, use: http://YOUR_PC_IP:8501
echo.

REM Run Streamlit
streamlit run frontend/streamlit_app.py --server.address 0.0.0.0

pause


