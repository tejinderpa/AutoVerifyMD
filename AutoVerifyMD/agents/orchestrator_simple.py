"""
AutoVerifyMD Orchestrator - Simple version for hackathon demo
Runs validation cycles and provides REST API for manual triggers
"""

import logging
import os
import sys
from pathlib import Path
from datetime import datetime
import time
import threading

# Add agents directory to path
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from data_validation_agent import run_validation_cycle
from qa_reporting_agent import run_quality_audit

# Setup logging
log_dir = Path(__file__).parent.parent / "logs"
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_dir / "orchestrator.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("orchestrator")

# Initialize FastAPI
app = FastAPI(title="AutoVerifyMD Orchestrator", version="1.0")

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "name": "AutoVerifyMD Orchestrator",
        "version": "1.0",
        "status": "running",
        "timestamp": datetime.now(datetime.UTC).isoformat()
    }

@app.get("/health")
def health():
    """Health check endpoint"""
    return {
        "status": "ok",
        "time": datetime.now(datetime.UTC).isoformat(),
        "uptime": "available"
    }

@app.api_route("/trigger/orchestrate", methods=["GET", "POST"])
def trigger_orchestrate():
    """Trigger full orchestration cycle (validation + reporting)"""
    logger.info("Manual orchestration triggered")
    
    def run_cycle():
        try:
            logger.info("Starting Data Validation cycle...")
            run_validation_cycle(batch_size=50)
            time.sleep(1)
            
            logger.info("Starting QA Reporting...")
            run_quality_audit()
            
            logger.info("Orchestration cycle complete!")
        except Exception as e:
            logger.exception(f"Orchestration failed: {e}")
    
    # Run in background thread
    thread = threading.Thread(target=run_cycle, daemon=True)
    thread.start()
    
    return {
        "status": "accepted",
        "message": "Orchestration cycle triggered",
        "timestamp": datetime.now(datetime.UTC).isoformat()
    }

@app.post("/trigger/validate")
def trigger_validate():
    """Trigger validation agent only"""
    logger.info("Manual validation triggered")
    
    def run_validation():
        try:
            logger.info("Starting Data Validation cycle...")
            run_validation_cycle(batch_size=50)
            logger.info("Validation cycle complete!")
        except Exception as e:
            logger.exception(f"Validation failed: {e}")
    
    thread = threading.Thread(target=run_validation, daemon=True)
    thread.start()
    
    return {
        "status": "accepted",
        "message": "Validation triggered",
        "timestamp": datetime.now(datetime.UTC).isoformat()
    }

@app.post("/trigger/report")
def trigger_report():
    """Trigger QA reporting only"""
    logger.info("Manual report generation triggered")
    
    def run_report():
        try:
            logger.info("Generating QA report...")
            run_quality_audit()
            logger.info("Report generation complete!")
        except Exception as e:
            logger.exception(f"Report generation failed: {e}")
    
    thread = threading.Thread(target=run_report, daemon=True)
    thread.start()
    
    return {
        "status": "accepted",
        "message": "Report generation triggered",
        "timestamp": datetime.now(datetime.UTC).isoformat()
    }

@app.get("/status")
def get_status():
    """Get current system status"""
    db_path = Path(__file__).parent.parent / "data" / "providers.db"
    reports_dir = Path(__file__).parent.parent / "reports"
    
    db_exists = db_path.exists()
    
    report_count = 0
    if reports_dir.exists():
        report_count = len(list(reports_dir.glob("quality_report_*.txt")))
    
    return {
        "database_exists": db_exists,
        "reports_generated": report_count,
        "timestamp": datetime.now(datetime.UTC).isoformat()
    }

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info("=" * 60)
    logger.info("AutoVerifyMD Orchestrator Starting")
    logger.info("=" * 60)
    logger.info(f"Logging to: {log_dir / 'orchestrator.log'}")
    logger.info("API available at: http://0.0.0.0:8501")
    logger.info("Endpoints:")
    logger.info("  GET  /health              - Health check")
    logger.info("  GET  /status              - System status")
    logger.info("  POST /trigger/orchestrate - Run full cycle")
    logger.info("  POST /trigger/validate    - Run validation only")
    logger.info("  POST /trigger/report      - Generate report only")
    logger.info("=" * 60)
    
    # Start FastAPI server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8501,
        log_level="info"
    )
