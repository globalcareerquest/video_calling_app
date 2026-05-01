@echo off
REM Install streamlit-webrtc for camera functionality

echo ========================================
echo Installing streamlit-webrtc
echo ========================================
echo.

pip install streamlit-webrtc

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo Now restart Streamlit:
echo   cd frontend
echo   streamlit run streamlit_app.py --server.address 0.0.0.0
echo.
pause

