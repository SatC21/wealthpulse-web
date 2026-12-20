# services.py — Business logic for Live Stock Quotes (yfinance) & Expense Totals (Sub-Task 4.1)

import yfinance as yf

def enrich_watchlist_with_live_quotes(watchlist: list[dict]) -> list[dict]:
    """Fetch live Yahoo Finance prices for each ticker and compute gain/loss vs. target price."""
    enriched = []

    for item in watchlist:
        ticker_symbol = item["ticker"]
        target_price = float(item["price"])
        live_price = target_price
        is_live = False

        try:
            stock_info = yf.Ticker(ticker_symbol).fast_info
            fetched = stock_info.get("lastPrice") or stock_info.get("previousClose")
            if fetched and float(fetched) > 0:
                live_price = round(float(fetched), 2)
                is_live = True
        except Exception:
            # Offline / rate-limit fallback: keep database target price without crashing
            live_price = target_price

        diff = round(live_price - target_price, 2)
        pct_change = round((diff / target_price) * 100, 2) if target_price > 0 else 0.0

        enriched.append(
            {
                "id": item["id"],
                "ticker": ticker_symbol,
                "company": item["company"],
                "target_price": target_price,
                "live_price": live_price,
                "diff": diff,
                "pct_change": pct_change,
                "is_live": is_live,
            }
        )

    return enriched

def calculate_expense_summary(expenses: list[dict]) -> dict:
    """Compute total spending, average transaction size, and category breakdown."""
    total_spent = round(sum(item["amount"] for item in expenses), 2)
    tx_count = len(expenses)
    avg_spent = round(total_spent / tx_count, 2) if tx_count > 0 else 0.0

    category_totals: dict[str, float] = {}
    for item in expenses:
        cat = item["category"]
        category_totals[cat] = round(category_totals.get(cat, 0.0) + item["amount"], 2)

    # Sort categories highest-to-lowest spend
    sorted_categories = sorted(
        [
            {
                "category": cat,
                "amount": amt,
                "pct": round((amt / total_spent) * 100, 1) if total_spent > 0 else 0.0,
            }
            for cat, amt in category_totals.items()
        ],
        key=lambda x: x["amount"],
        reverse=True,
    )

    return {
        "total_expenses": total_spent,
        "avg_expense": avg_spent,
        "categories": sorted_categories,
    }
