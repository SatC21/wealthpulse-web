# database.py — Dual-Mode Database Layer: SQL Server (Local) + SQLite Fallback (Cloud/CI)

import os
import sqlite3

try:
    import pyodbc
except ImportError:
    pyodbc = None

SQL_SERVER = os.getenv("SQL_SERVER", "localhost")
SQL_DATABASE = os.getenv("SQL_DATABASE", "WealthPulseDB")
ODBC_DRIVER = os.getenv("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")
SQLITE_PATH = os.getenv("SQLITE_PATH", "wealthpulse.db")

def _get_sqlserver_connection():
    if pyodbc is None:
        raise RuntimeError("pyodbc is not installed on this platform")
    conn_str = (
        f"DRIVER={{{ODBC_DRIVER}}};"
        f"SERVER={SQL_SERVER};"
        f"DATABASE={SQL_DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str, timeout=2)

def _init_sqlite() -> sqlite3.Connection:
    """Create and seed local SQLite tables if running in cloud/CI without SQL Server."""
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Expenses (
            ExpenseID   INTEGER PRIMARY KEY AUTOINCREMENT,
            Category    TEXT NOT NULL,
            Amount      REAL NOT NULL CHECK (Amount > 0),
            ExpenseDate TEXT NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Watchlist (
            WatchlistID INTEGER PRIMARY KEY AUTOINCREMENT,
            Ticker      TEXT NOT NULL UNIQUE,
            CompanyName TEXT NOT NULL,
            TargetPrice REAL DEFAULT 0.0
        );
    """)

    # Seed initial rows once if tables are empty
    if cursor.execute("SELECT COUNT(*) FROM Expenses").fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO Expenses (Category, Amount, ExpenseDate) VALUES (?, ?, ?);",
            [
                ("Groceries", 145.50, "2026-12-15"),
                ("Cloud Lab (Azure)", 18.25, "2026-12-17"),
                ("Utilities", 92.00, "2026-12-18"),
            ],
        )

    if cursor.execute("SELECT COUNT(*) FROM Watchlist").fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO Watchlist (Ticker, CompanyName, TargetPrice) VALUES (?, ?, ?);",
            [
                ("MSFT", "Microsoft", 438.20),
                ("NVDA", "NVIDIA", 136.50),
                ("AMZN", "Amazon", 225.10),
            ],
        )

    conn.commit()
    return conn


def get_active_engine() -> str:
    """Return 'SQL Server' when reachable, otherwise 'SQLite (Cloud Fallback)'."""
    if os.getenv("USE_SQLITE", "").lower() == "true":
        return "SQLite (Cloud Fallback)"
    try:
        with _get_sqlserver_connection():
            return "SQL Server"
    except Exception:
        return "SQLite (Cloud Fallback)"


def fetch_all_expenses() -> list[dict]:
    if get_active_engine() == "SQL Server":
        sql = """
            SELECT ExpenseID, Category, Amount, CONVERT(VARCHAR(10), ExpenseDate, 23) AS ExpenseDate
            FROM dbo.Expenses
            ORDER BY ExpenseDate DESC, ExpenseID DESC;
        """
        with _get_sqlserver_connection() as conn:
            rows = conn.cursor().execute(sql).fetchall()
            return [
                {
                    "id": row.ExpenseID,
                    "category": row.Category,
                    "amount": float(row.Amount),
                    "date": row.ExpenseDate,
                }
                for row in rows
            ]

    with _init_sqlite() as conn:
        rows = conn.execute(
            "SELECT ExpenseID, Category, Amount, ExpenseDate FROM Expenses ORDER BY ExpenseDate DESC, ExpenseID DESC;"
        ).fetchall()
        return [
            {
                "id": row["ExpenseID"],
                "category": row["Category"],
                "amount": float(row["Amount"]),
                "date": row["ExpenseDate"],
            }
            for row in rows
        ]


def insert_expense(category: str, amount: float, expense_date: str) -> None:
    clean_cat = category.strip()
    clean_amt = round(amount, 2)

    if get_active_engine() == "SQL Server":
        sql = "INSERT INTO dbo.Expenses (Category, Amount, ExpenseDate) VALUES (?, ?, ?);"
        with _get_sqlserver_connection() as conn:
            conn.cursor().execute(sql, (clean_cat, clean_amt, expense_date))
            conn.commit()
        return

    with _init_sqlite() as conn:
        conn.execute(
            "INSERT INTO Expenses (Category, Amount, ExpenseDate) VALUES (?, ?, ?);",
            (clean_cat, clean_amt, expense_date),
        )
        conn.commit()


def delete_expense(expense_id: int) -> None:
    if get_active_engine() == "SQL Server":
        with _get_sqlserver_connection() as conn:
            conn.cursor().execute("DELETE FROM dbo.Expenses WHERE ExpenseID = ?;", (expense_id,))
            conn.commit()
        return

    with _init_sqlite() as conn:
        conn.execute("DELETE FROM Expenses WHERE ExpenseID = ?;", (expense_id,))
        conn.commit()


def fetch_watchlist() -> list[dict]:
    if get_active_engine() == "SQL Server":
        sql = "SELECT WatchlistID, Ticker, CompanyName, TargetPrice FROM dbo.Watchlist ORDER BY WatchlistID ASC;"
        with _get_sqlserver_connection() as conn:
            rows = conn.cursor().execute(sql).fetchall()
            return [
                {
                    "id": row.WatchlistID,
                    "ticker": row.Ticker,
                    "company": row.CompanyName,
                    "price": float(row.TargetPrice or 0.0),
                }
                for row in rows
            ]

    with _init_sqlite() as conn:
        rows = conn.execute(
            "SELECT WatchlistID, Ticker, CompanyName, TargetPrice FROM Watchlist ORDER BY WatchlistID ASC;"
        ).fetchall()
        return [
            {
                "id": row["WatchlistID"],
                "ticker": row["Ticker"],
                "company": row["CompanyName"],
                "price": float(row["TargetPrice"] or 0.0),
            }
            for row in rows
        ]
