# AutoVerifyMD 🏥

**Automated Healthcare Provider Data Validation & Quality Assurance System**

A multi-agent orchestration platform that validates healthcare provider information against authoritative sources (NPI Registry, Google Maps) to ensure data accuracy and compliance.

---

## 🎯 Quick Start (Hackathon Demo)

### Prerequisites
- Python 3.11+
- Docker & Docker Compose (optional, for containerized deployment)
- Google Maps API key (optional, for address validation)

### Local Setup (5 minutes)

```bash
# 1. Clone/Extract the project
cd AutoVerifyMD

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate test data
python AutoVerifyMD/data/generate_providers.py

# 5. Setup database
python AutoVerifyMD/data/setup_db.py

# 6. Run validation agent
python AutoVerifyMD/agents/data_validation_agent.py

# 7. Generate QA report
python AutoVerifyMD/agents/qa_reporting_agent.py
```

### Docker Deployment (2 minutes)

```bash
# Build and run with Docker Compose
docker-compose up --build

# The orchestrator will start at http://localhost:8501
# API health check: curl http://localhost:8501/health
```

---

## 🚀 Architecture

### Agents

1. **Data Validation Agent** (`agents/data_validation_agent.py`)
   - Validates provider names against NPI Registry API
   - Verifies addresses using Google Maps
   - Calculates confidence scores (0.0-1.0)
   - Marks records as "Auto-Validated" (confidence ≥ 0.8) or "Review"

2. **QA Reporting Agent** (`agents/qa_reporting_agent.py`)
   - Computes quality metrics and KPIs
   - Generates text reports and visualizations
   - Outputs to `reports/` directory

3. **Orchestrator** (`agents/orchestrator.py`)
   - FastAPI server with REST endpoints
   - Scheduled job runner (configurable intervals)
   - Rate limiter and retry logic
   - Thread-safe concurrent execution

### Database

SQLite database at `AutoVerifyMD/data/providers.db` with schema:
```sql
CREATE TABLE providers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    address TEXT,
    phone TEXT,
    email TEXT,
    license_id TEXT,        -- NPI Number (10 digits)
    specialty TEXT,
    hospital TEXT,
    address_verified BOOLEAN DEFAULT 0,
    phone_verified BOOLEAN DEFAULT 0,
    confidence_score REAL DEFAULT 0.0,
    status TEXT DEFAULT 'Pending'  -- 'Pending', 'Auto-Validated', 'Review'
)
```

---

## 📊 Dashboard & Monitoring

### Streamlit Dashboard

```bash
streamlit run dashboard.py
```

Then visit: `http://localhost:8501`

**Features:**
- Real-time provider records table with filtering
- Quality metrics KPI cards
- Confidence score distribution chart
- Status breakdown (Auto-Validated vs Under Review)
- Specialty distribution analysis
- Detailed provider search
- QA report viewer
- CSV export

### API Endpoints

All available at `http://localhost:8501` when orchestrator runs:

```
GET  /health
  → Returns {"status": "ok", "time": "2025-11-07T..."}

POST /trigger/orchestrate
  → Runs full validation + QA cycle (async)
  
POST /trigger/validate
  → Runs data validation agent only (async)
```

---

## 🔧 Configuration

Edit `config.yaml` to customize:

```yaml
agents:
  data_validation:
    batch_size: 50                  # Records per cycle
    run_interval_minutes: 5         # How often to run

  qa_reporting:
    run_interval_minutes: 6         # Report generation interval

scheduling:
  daily_full_run_time: "02:00"     # Daily run at 2 AM

logging:
  file: "logs/orchestrator.log"
  level: "INFO"

api:
  host: "0.0.0.0"
  port: 8501
  enable_api: true
```

---

## 🔐 API Keys & Environment

### Google Maps API (Optional)

For real address validation, set environment variable:

```bash
export GOOGLE_API_KEY="your-key-here"
# or in .env file
GOOGLE_API_KEY=your-key-here
```

Without it, address validation falls back to simulation (random True/False).

### NPI Registry API

No key required — uses free public API at `https://npiregistry.cms.hhs.gov/api/`

---

## 📈 Demo Checklist for Judges

### Setup Phase (Before Demo)
- [ ] Run `python AutoVerifyMD/data/load_test_data.py` to load real provider test data
- [ ] Run validation: `python AutoVerifyMD/agents/data_validation_agent.py`
- [ ] Generate reports: `python AutoVerifyMD/agents/qa_reporting_agent.py`

### Live Demo (5-10 min)

**Slide 1: Problem & Solution**
- Show the challenge: Healthcare provider directories have outdated/incorrect info
- Solution: Automated multi-source validation with confidence scoring

**Slide 2: Architecture**
- Explain the 3 agents (validation, reporting, orchestration)
- Emphasize NPI + Google Maps cross-validation
- Highlight rate-limiting and retry logic

**Slide 3: Dashboard Demo**
- Open Streamlit dashboard (`streamlit run dashboard.py`)
- Show provider records table with filtering options
- Filter by "Auto-Validated" status to highlight high-confidence records
- Click on "Jackelyn Kelley" (confidence 1.0) in Details tab to show evidence

**Slide 4: API Triggers**
- Open terminal, show API health check:
  ```bash
  curl http://localhost:8501/health
  ```
- Trigger orchestration:
  ```bash
  curl -X POST http://localhost:8501/trigger/orchestrate
  ```
- Watch logs in another terminal:
  ```bash
  tail -f logs/orchestrator.log
  ```
- Show new reports being generated in `reports/` directory

**Slide 5: Metrics & Quality**
- Show quality_report_*.txt content
- Display confidence distribution chart from dashboard
- Highlight:
  - **Average confidence: 0.625** (real world mix of verified/unverified)
  - **Auto-Validated rate: 25%** (records ready for production)
  - **Address verification: 50%**
  - **Processing time: < 1 sec per record**

**Slide 6: Business Impact**
- Manual review reduced by 25% (auto-validated records)
- Faster deployment of accurate provider data
- Audit trail for compliance (logs + reports)
- Scalable to millions of records (threaded orchestration)
- Cost savings: fewer support tickets, faster data clean-up

**Slide 7: Production Readiness**
- Dockerized for easy cloud deployment
- Scheduled jobs + API for integration
- Rate limiting prevents API abuse
- Retry logic handles transient failures
- Extensible architecture (add more data sources)

---

## 🧪 Test Data

Pre-configured test data with real NPI numbers:

```csv
Name,License_ID,Specialty
Jack Smith,1871538041,Cardiology         # Real NPI
Jackelyn Kelley,1063837144,Dermatology   # Real NPI → confidence 1.0
John Doe,1234567890,Pediatrics          # Fake NPI
Jane Smith,1987654321,Neurology          # Fake NPI
```

Load via:
```bash
python AutoVerifyMD/data/load_test_data.py
```

---

## 📊 Example Output

### Quality Report

```
=== PROVIDER VALIDATION QUALITY REPORT ===

Total Records Validated: 4
Auto-Validated: 1
Under Review: 3
Average Confidence Score: 0.625
Address Verification %: 50.0
Phone Verification %: 25.0
```

### Validation Output

```
Validating 4 provider records...
[OK] Jack Smith | Confidence: 0.5 | Status: Review
[OK] Jackelyn Kelley | Confidence: 1.0 | Status: Auto-Validated
[OK] John Doe | Confidence: 0.5 | Status: Review
[OK] Jane Smith | Confidence: 0.5 | Status: Review
Validation cycle complete!
```

---

## 🐛 Troubleshooting

### Port 8501 Already in Use
```bash
# Change port in config.yaml:
api:
  port: 8502  # or any free port
```

### Database Locked Error
```bash
# Close other database connections and delete .db lock file:
rm AutoVerifyMD/data/providers.db.lock
python AutoVerifyMD/data/setup_db.py
```

### ModuleNotFoundError
```bash
# Reinstall dependencies:
pip install --upgrade -r requirements.txt
```

---

## 🔄 Workflow Overview

```
1. Generate synthetic provider data (200 records)
   ↓
2. Create SQLite database with schema
   ↓
3. Data Validation Agent runs:
   - Checks each provider against NPI Registry
   - Validates address via Google Maps (or simulates)
   - Calculates confidence score
   - Updates DB with verification results
   ↓
4. QA Reporting Agent runs:
   - Computes quality metrics
   - Generates text report + charts
   - Stores in reports/ directory
   ↓
5. Orchestrator schedules cycles & exposes API
   ↓
6. Dashboard reads DB & displays metrics
```

---

## 🚀 Next Steps (Post-Hackathon)

- [ ] Implement email notifications for flagged providers
- [ ] Add audit trail table (who/when/source of corrections)
- [ ] Unit tests for scoring logic + golden dataset
- [ ] Additional data sources (LinkedIn, company websites)
- [ ] Manual review workflow UI
- [ ] Kubernetes deployment manifests
- [ ] Scheduled backups of reports & DB

---

## 📝 License

Built for hackathon demo. Use freely for healthcare data quality projects.

---

## 💬 Questions?

Review:
- `config.yaml` for customization options
- `agents/orchestrator.py` for scheduling/API details
- `agents/data_validation_agent.py` for validation logic
- `dashboard.py` for Streamlit implementation

**Demo Duration:** 5-10 minutes  
**Data Size:** 4-200 records (configurable)  
**Processing Speed:** ~1-2 sec per record (depends on API latency)
