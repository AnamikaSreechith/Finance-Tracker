# Ledger — Personal Finance Tracker

A small Flask + SQLite web app for logging income/expenses and seeing
where your money goes, with charts built on Chart.js.

## Project structure
```
finance_tracker/
├── app.py                 # Flask app (routes + database logic)
├── requirements.txt
├── templates/
│   └── index.html         # Dashboard page
└── static/
    ├── css/style.css       # Ledger/paper theme
    └── js/app.js           # Chart.js rendering
```

## How to run it in VS Code

1. **Open the folder** in VS Code: `File > Open Folder... > finance_tracker`

2. **Create a virtual environment** (recommended). Open a terminal in VS Code
   (`` Ctrl+` `` / `` Cmd+` ``) and run:
   ```bash
   python -m venv venv
   ```
   Activate it:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**:
   ```bash
   python app.py
   ```
   You should see something like `Running on http://127.0.0.1:5000`.

5. **Open it in your browser**: go to `http://127.0.0.1:5000`.

A file called `finance.db` (SQLite database) will be created automatically
the first time you run the app — that's where all your transactions live.
It's just a local file, so delete it any time to start fresh.

## What it does

- **Add entries** — pick income or expense, a date, category, amount, and
  an optional note.
- **Dashboard totals** — total income, total expense, and running balance.
- **Category breakdown** — a doughnut chart of where your expenses go.
- **Monthly trend** — a bar chart comparing income vs. expense by month.
- **Ledger table** — every transaction, newest first, with a "void" button
  to delete a row.

## Ideas to extend it (good next steps for a data-science project)

- Add a `pandas`-powered `/api/insights` route that computes things like
  average daily spend, biggest category, or a savings rate.
- Add monthly **budgets per category** and flag when you go over.
- Export transactions to CSV (`pandas.DataFrame(...).to_csv(...)`).
- Add user login (Flask-Login) if you want multiple people to use it.
- Deploy it (Render, Railway, PythonAnywhere) so you can use it from your phone.

## Notes on the code

- Everything is stored in **SQLite** via the built-in `sqlite3` module — no
  external database server needed.
- The two chart endpoints (`/api/category-breakdown`, `/api/monthly-trend`)
  return plain JSON, which `static/js/app.js` fetches and feeds into
  Chart.js. If you want to compute those aggregates with `pandas` instead
  of raw SQL (good practice for your data science track), that logic lives
  entirely inside `app.py` and is easy to swap out.
