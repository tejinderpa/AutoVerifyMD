@echo off
REM AutoVerifyMD - Quick Demo Script for Windows
REM Run this to set up and demo AutoVerifyMD in 2 minutes

echo ========================================
echo AutoVerifyMD - Hackathon Demo Setup
echo ========================================
echo.

echo [STEP 1] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo [STEP 2] Installing dependencies...
pip install -q -r requirements.txt

echo [STEP 3] Generating test data...
python AutoVerifyMD\data\generate_providers.py

echo [STEP 4] Setting up database...
python AutoVerifyMD\data\load_test_data.py

echo [STEP 5] Running validation...
python AutoVerifyMD\agents\data_validation_agent.py

echo.
echo [STEP 6] Generating reports...
python AutoVerifyMD\agents\qa_reporting_agent.py

echo.
echo ========================================
echo [OK] Demo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo.
echo 1. View the dashboard:
echo    streamlit run dashboard.py
echo.
echo 2. Or start the API server:
echo    cd AutoVerifyMD\agents
echo    python orchestrator_simple.py
echo.
echo 3. Then test in another terminal:
echo    curl http://localhost:8501/health
echo    curl -X POST http://localhost:8501/trigger/orchestrate
echo.
echo 4. Check reports in: AutoVerifyMD\reports\
echo.

pause
