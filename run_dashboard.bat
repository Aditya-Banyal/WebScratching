@echo off
cd /d "%~dp0"
echo Starting Streamlit Dashboard...
echo.
streamlit run ui/dashboard.py --server.port 8501 --server.headless true
pause

