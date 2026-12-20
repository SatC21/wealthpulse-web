# main.py — FastAPI + SQL Server/SQLite + Live Stocks + Maintenance Mode Switch

import os
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import database
import services

app = FastAPI(
    title="WealthPulse — Personal Expense & Stock Tracker",
    description="Full-stack FastAPI + SQL Server / SQLite web application",
    version="1.0.0",
)

# Maintenance Mode Gatekeeper — runs BEFORE every incoming route
@app.middleware("http")
async def maintenance_mode_gatekeeper(request: Request, call_next):
    # Keep /health reachable so Render knows the server is still alive
    if os.getenv("MAINTENANCE_MODE", "").lower() == "true" and request.url.path != "/health":
        return HTMLResponse(
            status_code=503,
            content="""
            <html>
                <body style="font-family: Arial, sans-serif; text-align: center; margin-top: 100px;">
                    <h1>WealthPulse is Under Scheduled Maintenance</h1>
                    <p>We are upgrading our database. Please check back in 10 minutes.</p>
                </body>
            </html>
            """,
        )
    return await call_next(request)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
def home_page(request: Request, category: str | None = None):
    engine = database.get_active_engine()
    all_expenses = database.fetch_all_expenses()
    raw_stocks = database.fetch_watchlist()

    summary = services.calculate_expense_summary(all_expenses)
    live_stocks = services.enrich_watchlist_with_live_quotes(raw_stocks)

    # Filter table rows if a category query param (?category=...) is selected
    clean_category = category.strip() if category else None
    if clean_category:
        filtered_expenses = [
            item for item in all_expenses if item["category"].lower() == clean_category.lower()
        ]
    else:
        filtered_expenses = all_expenses

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "expenses": filtered_expenses,
            "total_count": len(all_expenses),
            "selected_category": clean_category,
            "stocks": live_stocks,
            "summary": summary,
            "db_engine": engine,
        },
    )

@app.post("/add-expense")
def add_expense(
    category: str = Form(...),
    amount: float = Form(...),
    date: str = Form(...),
):
    database.insert_expense(category=category, amount=amount, expense_date=date)
    return RedirectResponse(url="/", status_code=303)

@app.post("/delete-expense/{expense_id}")
def remove_expense(expense_id: int):
    database.delete_expense(expense_id=expense_id)
    return RedirectResponse(url="/", status_code=303)

@app.get("/about", response_class=HTMLResponse)
def about_page(request: Request):
    return templates.TemplateResponse(request=request, name="about.html")

@app.get("/api/expenses")
def get_expenses():
    expenses = database.fetch_all_expenses()
    summary = services.calculate_expense_summary(expenses)
    return {"count": len(expenses), "summary": summary, "expenses": expenses}

@app.get("/api/stocks")
def get_stocks():
    raw_stocks = database.fetch_watchlist()
    live_stocks = services.enrich_watchlist_with_live_quotes(raw_stocks)
    return {"count": len(live_stocks), "watchlist": live_stocks}

@app.get("/health")
def health_check():
    return {
        "server": "Uvicorn + FastAPI",
        "database": database.get_active_engine(),
        "healthy": True,
    }
