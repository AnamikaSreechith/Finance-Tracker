"""
Personal Finance Tracker
-------------------------
A small Flask + SQLite web app for logging income/expenses and
visualizing them with charts.

Run with:  python app.py
Then open: http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os
import calendar
from datetime import datetime, date
from collections import defaultdict

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "finance.db")

# Change this to your own name — it shows up in the dashboard greeting.
USER_NAME = "Anamika"

# Colour palette used (in order) for expense categories in the donut chart.
CATEGORY_COLORS = [
    "#8B7CF6",  # purple
    "#22C08C",  # green
    "#F5A742",  # amber
    "#F1667E",  # pink/red
    "#4CA6E0",  # blue
    "#B98CE0",  # violet
    "#5FBFB3",  # teal
]

# Keyword -> emoji, used to pick an icon for the "Recent Transactions" list.
ICON_RULES = [
    (("salary", "income", "paycheck", "wage"), "\U0001F4B0"),   # money bag
    (("grocery", "groceries", "food", "supermarket"), "\U0001F6D2"),  # cart
    (("rent", "housing", "mortgage", "home"), "\U0001F3E0"),   # house
    (("fuel", "gas", "petrol", "transport", "commute"), "\u26FD"),  # fuel pump
    (("shopping", "amazon", "clothes", "clothing"), "\U0001F6CD\uFE0F"),  # bag
    (("entertainment", "movie", "netflix", "game"), "\U0001F3AC"),  # clapper
    (("health", "medical", "doctor", "pharmacy"), "\U0001F48A"),  # pill
    (("travel", "flight", "trip", "vacation"), "\u2708\uFE0F"),  # plane
    (("bill", "electric", "water", "utility", "utilities"), "\U0001F4A1"),  # bulb
    (("investment", "savings", "stock", "mutual"), "\U0001F4C8"),  # chart up
]


def pick_icon(category, ttype):
    cat = (category or "").lower()
    for keywords, emoji in ICON_RULES:
        if any(k in cat for k in keywords):
            return emoji
    return "\u2B06\uFE0F" if ttype == "income" else "\U0001F4B3"  # up arrow / card


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            note TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def month_key(d):
    return d.strftime("%Y-%m")


def prev_month_key(d):
    first_of_month = d.replace(day=1)
    last_day_prev = first_of_month.fromordinal(first_of_month.toordinal() - 1)
    return last_day_prev.strftime("%Y-%m")


def pct_change(current, previous):
    """Return a rounded percentage change, or None if there's no baseline."""
    if previous == 0:
        return None
    return round((current - previous) / previous * 100, 1)


# ---------------------------------------------------------------------------
# Routes - pages
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM transactions ORDER BY date DESC, id DESC"
    ).fetchall()
    conn.close()

    income = sum(r["amount"] for r in rows if r["type"] == "income")
    expense = sum(r["amount"] for r in rows if r["type"] == "expense")
    balance = income - expense
    savings = max(balance, 0)  # simple placeholder: unspent income

    # ---- month-over-month deltas for the stat cards ----
    today = datetime.now().date()
    cur_key = month_key(today)
    prev_key = prev_month_key(today)

    cur_income = cur_expense = prev_income = prev_expense = 0.0
    for r in rows:
        try:
            d = datetime.strptime(r["date"], "%Y-%m-%d").date()
        except ValueError:
            continue
        mk = month_key(d)
        if mk == cur_key:
            if r["type"] == "income":
                cur_income += r["amount"]
            else:
                cur_expense += r["amount"]
        elif mk == prev_key:
            if r["type"] == "income":
                prev_income += r["amount"]
            else:
                prev_expense += r["amount"]

    cur_balance = cur_income - cur_expense
    prev_balance = prev_income - prev_expense

    deltas = {
        "income": pct_change(cur_income, prev_income),
        "expense": pct_change(cur_expense, prev_expense),
        "balance": pct_change(cur_balance, prev_balance),
        "savings": pct_change(max(cur_balance, 0), max(prev_balance, 0)),
    }

    # ---- greeting based on time of day ----
    hour = datetime.now().hour
    if hour < 12:
        greeting = "Good morning"
    elif hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"

    # ---- recent transactions (last 5) with icons ----
    recent = []
    for r in rows[:5]:
        recent.append(
            {
                "id": r["id"],
                "date": r["date"],
                "category": r["category"],
                "type": r["type"],
                "amount": r["amount"],
                "icon": pick_icon(r["category"], r["type"]),
            }
        )

    return render_template(
        "index.html",
        user_name=USER_NAME,
        greeting=greeting,
        transactions=rows,
        recent=recent,
        income=round(income, 2),
        expense=round(expense, 2),
        balance=round(balance, 2),
        savings=round(savings, 2),
        deltas=deltas,
        today=today.strftime("%Y-%m-%d"),
    )


@app.route("/add", methods=["POST"])
def add_transaction():
    date_str = request.form.get("date")
    ttype = request.form.get("type")
    category = request.form.get("category", "").strip() or "General"
    amount = request.form.get("amount")
    note = request.form.get("note", "").strip()

    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return redirect(url_for("index"))

    if not date_str or ttype not in ("income", "expense") or amount <= 0:
        return redirect(url_for("index"))

    conn = get_db()
    conn.execute(
        "INSERT INTO transactions (date, type, category, amount, note) VALUES (?, ?, ?, ?, ?)",
        (date_str, ttype, category, amount, note),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:tx_id>", methods=["POST"])
def delete_transaction(tx_id):
    conn = get_db()
    conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Routes - JSON APIs for charts
# ---------------------------------------------------------------------------
@app.route("/api/category-breakdown")
def category_breakdown():
    """Expense totals grouped by category, for the donut chart."""
    conn = get_db()
    rows = conn.execute(
        "SELECT category, SUM(amount) as total FROM transactions "
        "WHERE type='expense' GROUP BY category ORDER BY total DESC"
    ).fetchall()
    conn.close()

    total = sum(r["total"] for r in rows) or 1
    labels, values, colors, percents = [], [], [], []
    for i, r in enumerate(rows):
        labels.append(r["category"])
        values.append(round(r["total"], 2))
        colors.append(CATEGORY_COLORS[i % len(CATEGORY_COLORS)])
        percents.append(round(r["total"] / total * 100))

    return jsonify(
        {"labels": labels, "values": values, "colors": colors, "percents": percents}
    )


@app.route("/api/monthly-trend")
def monthly_trend():
    """Income vs expense totals for the trailing 6 months, for the bar chart."""
    conn = get_db()
    rows = conn.execute("SELECT date, type, amount FROM transactions").fetchall()
    conn.close()

    monthly = defaultdict(lambda: {"income": 0.0, "expense": 0.0})
    for r in rows:
        try:
            d = datetime.strptime(r["date"], "%Y-%m-%d").date()
        except ValueError:
            continue
        monthly[month_key(d)][r["type"]] += r["amount"]

    # Build the trailing 6 months (including the current one) so the chart
    # always has a consistent shape, even if some months have no data.
    today = datetime.now().date().replace(day=1)
    keys = []
    y, m = today.year, today.month
    for _ in range(6):
        keys.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    keys.reverse()

    labels = [calendar.month_abbr[int(k.split("-")[1])] for k in keys]
    return jsonify(
        {
            "labels": labels,
            "income": [round(monthly[k]["income"], 2) for k in keys],
            "expense": [round(monthly[k]["expense"], 2) for k in keys],
        }
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
