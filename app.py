"""
Expense Tracker backend - Flask + SQLite.

Run it locally with:
    pip install flask flask-cors
    python app.py
Then open http://127.0.0.1:5000 in your browser.
"""

import sqlite3

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS  # allows the HTML page to call the API from another port

app = Flask(__name__, static_url_path="", static_folder=".")
CORS(app)

DATABASE = "expenses.db"


def get_db():
    """Open a connection to the SQLite file (created automatically if missing)."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # lets us read columns by name, e.g. row["title"]
    return conn


def init_db():
    """Create the expenses table if it does not exist yet.

    SQLite version of the schema (see schema.sql for a MySQL-compatible
    version you can study).
    """
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


@app.route("/")
def home():
    """Serve the frontend page (index.html) when someone opens the site."""
    return send_from_directory(".", "index.html")


# ---------- API endpoints ----------

@app.route("/expenses", methods=["GET"])
def get_expenses():
    """GET /expenses - return every saved expense as JSON.

    SQL: SELECT all rows, newest date first.
    """
    conn = get_db()
    rows = conn.execute(
        "SELECT id, title, amount, category, date FROM expenses ORDER BY date DESC, id DESC"
    ).fetchall()
    conn.close()
    # sqlite3.Row objects are converted to a list of dicts so jsonify can serialize them
    return jsonify([dict(row) for row in rows])


@app.route("/expenses", methods=["POST"])
def add_expense():
    """POST /expenses - save a new expense sent by the form.

    The frontend sends JSON like: {"title": "Coffee", "amount": 4.5, ...}
    SQL: INSERT the values into the table (placeholders prevent SQL injection).
    """
    data = request.get_json()

    # Basic validation: make sure the required fields are present
    if not data or not data.get("title") or data.get("amount") is None:
        return jsonify({"error": "Title and amount are required"}), 400

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO expenses (title, amount, category, date) VALUES (?, ?, ?, ?)",
        (data["title"], float(data["amount"]), data["category"], data["date"]),
    )
    conn.commit()
    new_id = cursor.lastrowid  # the id the database gave the new row
    conn.close()

    return jsonify({"id": new_id, **data}), 201  # 201 = "Created"


@app.route("/expenses/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id):
    """DELETE /expenses/<id> - remove one expense by its id.

    SQL: DELETE the row whose id matches the one in the URL.
    """
    conn = get_db()
    cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:  # no row matched that id
        return jsonify({"error": "Expense not found"}), 404
    return jsonify({"ok": True})


@app.route("/expenses/monthly", methods=["GET"])
def get_monthly_summary():
    """GET /expenses/monthly - total spending grouped by month.

    SQL: GROUP BY groups all rows that share the same month,
    and SUM() totals the amounts within each group. substr(date, 1, 7)
    keeps the first 7 characters of "YYYY-MM-DD", i.e. "YYYY-MM".
    ORDER BY sorts the groups oldest month first.
    """
    conn = get_db()
    rows = conn.execute(
        """
        SELECT substr(date, 1, 7) AS month, SUM(amount) AS total, COUNT(*) AS count
        FROM expenses
        GROUP BY month
        ORDER BY month ASC
        """
    ).fetchall()
    conn.close()
    # Round each month's total to 2 decimal places for clean display
    return jsonify(
        [{"month": r["month"], "total": round(r["total"], 2), "count": r["count"]} for r in rows]
    )


@app.route("/expenses/total", methods=["GET"])
def get_total():
    """GET /expenses/total - the sum of all expenses.

    SQL: SUM() adds up the amount column across every row.
    """
    conn = get_db()
    row = conn.execute("SELECT SUM(amount) AS total FROM expenses").fetchone()
    conn.close()
    # SUM() returns NULL when the table is empty, so fall back to 0
    total = row["total"] if row["total"] is not None else 0
    return jsonify({"total": round(total, 2)})


init_db()

if __name__ == "__main__":
    app.run(debug=True)
