# test_app.py — Automated Endpoint & Form CRUD Tests for WealthPulse (Sub-Task 5.1)

import os
import pytest
from fastapi.testclient import TestClient

import database
import main

@pytest.fixture(autouse=True)
def isolated_test_db(tmp_path, monkeypatch):
    """Point every test to a fresh, temporary SQLite file so SQL Server stays untouched."""
    test_db_file = tmp_path / "test_wealthpulse.db"
    monkeypatch.setenv("USE_SQLITE", "true")
    monkeypatch.setattr(database, "SQLITE_PATH", str(test_db_file))
    yield

client = TestClient(main.app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["healthy"] is True
    assert body["database"] == "SQLite (Cloud Fallback)"

def test_home_and_about_pages_render_html():
    home_res = client.get("/")
    assert home_res.status_code == 200
    assert "WealthPulse Dashboard" in home_res.text
    assert "Spending Breakdown by Category" in home_res.text

    about_res = client.get("/about")
    assert about_res.status_code == 200
    assert "About WealthPulse" in about_res.text

def test_api_expenses_and_stocks_json():
    exp_res = client.get("/api/expenses")
    assert exp_res.status_code == 200
    exp_data = exp_res.json()
    assert exp_data["count"] == 3
    assert exp_data["summary"]["total_expenses"] == 255.75

    stk_res = client.get("/api/stocks")
    assert stk_res.status_code == 200
    stk_data = stk_res.json()
    assert stk_data["count"] == 3
    assert len(stk_data["watchlist"]) == 3

def test_add_filter_and_delete_expense_form_flow():
    # 1. Submit a new expense via POST /add-expense (follow_redirects=False checks 303 redirect)
    post_res = client.post(
        "/add-expense",
        data={"category": "Coffee", "amount": "14.25", "date": "2026-12-20"},
        follow_redirects=False,
    )
    assert post_res.status_code == 303
    assert post_res.headers["location"] == "/"

    # 2. Verify new total ($255.75 + $14.25 = $270.00) and count (4) via API
    updated = client.get("/api/expenses").json()
    assert updated["count"] == 4
    assert updated["summary"]["total_expenses"] == 270.00

    # 3. Test category query filter (?category=Coffee)
    filter_res = client.get("/?category=Coffee")
    assert filter_res.status_code == 200
    assert "Filtered: Coffee" in filter_res.text

    # 4. Find the new Coffee row ID and delete it via POST /delete-expense/{id}
    coffee_id = next(item["id"] for item in updated["expenses"] if item["category"] == "Coffee")
    del_res = client.post(f"/delete-expense/{coffee_id}", follow_redirects=False)
    assert del_res.status_code == 303

    # 5. Confirm row count is back to 3
    final_data = client.get("/api/expenses").json()
    assert final_data["count"] == 3
