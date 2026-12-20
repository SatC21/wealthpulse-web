# WealthPulse (`wealthpulse-web`)

[![WealthPulse CI Pipeline](https://github.com)](https://github.com)

A full-stack **Personal Expense & Stock Watchlist Web Application** built with **Python, FastAPI, Jinja2, SQL Server, SQLite, and Yahoo Finance (`yfinance`)**, backed by automated **GitHub Actions CI** and live cloud hosting on **Render**.

**Live Demo:** [https://onrender.com](https://onrender.com)

---

## Key Features
* **Full-Stack Web UI & REST API:** Renders responsive HTML5/CSS3 dashboards (`GET /`, `GET /about`), interactive `POST` forms (`/add-expense`, `/delete-expense/{id}`), JSON endpoints (`/api/expenses`, `/api/stocks`, `/health`), and auto-generated Swagger docs (`/docs`).
* **Dual-Database Architecture (`database.py`):** Connects to local **Microsoft SQL Server (`WealthPulseDB`)** via parameterized `pyodbc` queries on Windows and seamlessly fails over to **SQLite** in Linux cloud and CI environments.
* **Live Market Data & Analytics (`services.py`):** Pulls live stock quotes via `yfinance` to compute gain/loss vs. target prices and calculates monthly spending KPIs and category breakdown bars.
* **Zero-Downtime Admin Maintenance Mode:** Environment-driven FastAPI HTTP middleware (`MAINTENANCE_MODE=true`) returns a clean `503 Service Unavailable` page while keeping `/health` active.

---

## Project Structure
```text
wealthpulse-web/
├── .github/workflows/ci.yml   # GitHub Actions CI (flake8 + pytest)
├── static/style.css           # Custom responsive dashboard styling
├── templates/                 # Jinja2 HTML templates (base.html, index.html, about.html)
├── database.py                # Dual-mode SQL Server & SQLite CRUD layer
├── main.py                    # FastAPI routes, middleware & template rendering
├── services.py                # Live yfinance quotes & expense aggregations
├── schema.sql                 # Idempotent T-SQL schema & seed script for SQL Server
├── test_app.py                # Automated pytest + httpx endpoint & CRUD tests
└── requirements.txt           # Cross-platform Python dependencies
```

---

## Run Locally (Windows + SQL Server)
```powershell
# 1. Create & activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Initialize local SQL Server database
sqlcmd -S localhost -E -C -i schema.sql

# 4. Run automated test suite
pytest -v

# 5. Start local Uvicorn server
uvicorn main:app --reload
```
Open `http://127.0.0.1:8000` in your browser.
