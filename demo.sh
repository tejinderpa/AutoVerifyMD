#!/bin/bash
# AutoVerifyMD - Quick Demo Script
# Run this to set up and demo AutoVerifyMD in 2 minutes

set -e

echo "========================================"
echo "AutoVerifyMD - Hackathon Demo Setup"
echo "========================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Step 1: Creating virtual environment...${NC}"
python -m venv venv
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate

echo -e "${BLUE}Step 2: Installing dependencies...${NC}"
pip install -q -r requirements.txt

echo -e "${BLUE}Step 3: Generating test data...${NC}"
python AutoVerifyMD/data/generate_providers.py

echo -e "${BLUE}Step 4: Setting up database...${NC}"
python AutoVerifyMD/data/load_test_data.py

echo -e "${BLUE}Step 5: Running validation...${NC}"
python AutoVerifyMD/agents/data_validation_agent.py

echo ""
echo -e "${BLUE}Step 6: Generating reports...${NC}"
python AutoVerifyMD/agents/qa_reporting_agent.py

echo ""
echo "========================================"
echo -e "${GREEN}✅ Demo Setup Complete!${NC}"
echo "========================================"
echo ""
echo "Next steps:"
echo ""
echo "1. View the dashboard:"
echo "   streamlit run dashboard.py"
echo ""
echo "2. Or start the API server:"
echo "   cd AutoVerifyMD/agents"
echo "   python orchestrator_simple.py"
echo ""
echo "3. Then test in another terminal:"
echo "   curl http://localhost:8501/health"
echo "   curl -X POST http://localhost:8501/trigger/orchestrate"
echo ""
echo "4. Check reports in: AutoVerifyMD/reports/"
echo ""
