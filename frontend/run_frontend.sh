#!/bin/bash
# Linux/Mac script to run Streamlit frontend

echo "========================================"
echo "Starting Streamlit Frontend"
echo "========================================"
echo ""

# Check if streamlit is installed
if ! python -c "import streamlit" 2>/dev/null; then
    echo "[ERROR] Streamlit not installed!"
    echo "Installing dependencies..."
    pip install -r frontend/requirements.txt
fi

echo ""
echo "Starting Streamlit on http://localhost:8501"
echo ""
echo "To access from mobile, use: http://$(hostname -I | awk '{print $1}'):8501"
echo ""

# Run Streamlit
streamlit run frontend/streamlit_app.py --server.address 0.0.0.0


