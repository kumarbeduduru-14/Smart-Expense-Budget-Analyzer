from datetime import date, datetime
import csv
import io
import sqlite3

from flask import Flask, Response, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DATABASE = "expenses.db"
CATEGORIES = ["Food", "Travel", "Shopping", "Education", "Bills", "Health", "Entertainment", "Other"]


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        db.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES ('monthly_budget', '10000')"
        )


def current_month():
    return date.today().strftime("%Y-%m")


def get_dashboard_data():
    month = current_month()
    with get_db() as db:
        budget_row = db.execute(
            "SELECT value FROM settings WHERE key='monthly_budget'"
        ).fetchone()
        budget = float(budget_row["value"]) if budget_row else 10000.0

        total = db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE substr(expense_date, 1, 7)=?",
            (month,)
        ).fetchone()[0]

        count = db.execute(
            "SELECT COUNT(*) FROM expenses WHERE substr(expense_date, 1, 7)=?",
            (month,)
        ).fetchone()[0]

        latest = db.execute(
            "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC LIMIT 8"
        ).fetchall()

        categories = db.execute("""
            SELECT category, SUM(amount) AS total
            FROM expenses
            WHERE substr(expense_date, 1, 7)=?
            GROUP BY category
            ORDER BY total DESC
        """, (month,)).fetchall()

        monthly = db.execute("""
            SELECT substr(expense_date, 1, 7) AS month, SUM(amount) AS total
            FROM expenses
            GROUP BY substr(expense_date, 1, 7)
            ORDER BY month DESC
            LIMIT 6
        """).fetchall()

    monthly = list(reversed(monthly))
    remaining = budget - total
    percentage = (total / budget * 100) if budget > 0 else 0
    return {
        "budget": budget,
        "total": total,
        "remaining": remaining,
        "count": count,
        "latest": latest,
        "categories": categories,
        "monthly": monthly,
        "percentage": percentage,
        "month_label": date.today().strftime("%B %Y"),
    }


@app.route("/")
def index():
    data = get_dashboard_data()
    return render_template("index.html", data=data, categories=CATEGORIES, today=date.today().isoformat())


@app.route("/expenses")
def expenses():
    with get_db() as db:
        rows = db.execute(
            "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC"
        ).fetchall()
    return render_template("transactions.html", expenses=rows)


@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "")
    expense_date = request.form.get("expense_date", "")
    notes = request.form.get("notes", "").strip()

    try:
        amount = float(request.form.get("amount", ""))
        parsed_date = datetime.strptime(expense_date, "%Y-%m-%d")
        if not title or amount <= 0 or category not in CATEGORIES:
            raise ValueError
    except (ValueError, TypeError):
        flash("Please enter a valid title, positive amount, category and date.", "error")
        return redirect(url_for("index"))

    with get_db() as db:
        db.execute(
            """INSERT INTO expenses (title, amount, category, expense_date, notes)
               VALUES (?, ?, ?, ?, ?)""",
            (title, amount, category, parsed_date.date().isoformat(), notes)
        )
    flash("Expense added successfully.", "success")
    return redirect(url_for("index"))


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    with get_db() as db:
        db.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    flash("Expense deleted.", "success")
    return redirect(request.referrer or url_for("expenses"))


@app.route("/budget", methods=["POST"])
def update_budget():
    try:
        budget = float(request.form.get("budget", ""))
        if budget <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash("Budget must be a number greater than zero.", "error")
        return redirect(url_for("index"))

    with get_db() as db:
        db.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES ('monthly_budget', ?)",
            (str(budget),)
        )
    flash("Monthly budget updated.", "success")
    return redirect(url_for("index"))


@app.route("/export")
def export_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Title", "Amount", "Category", "Date", "Notes"])
    with get_db() as db:
        rows = db.execute(
            "SELECT id, title, amount, category, expense_date, notes FROM expenses ORDER BY expense_date DESC"
        ).fetchall()
    for row in rows:
        writer.writerow(list(row))

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=expense_report.csv"}
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
