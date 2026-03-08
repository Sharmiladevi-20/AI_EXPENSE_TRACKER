from flask import Flask, request, jsonify, render_template
import sqlite3
import re
from datetime import datetime

app = Flask(__name__)


# Create database table
def create_table():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amount REAL,
        category TEXT,
        description TEXT,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Chat route
@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message").lower()

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Greeting
    if "hello" in user_message or "hi" in user_message:
        reply = "Hello! How can I help you with your expenses?"

    # Add expense
    elif "spent" in user_message:
        match = re.search(r"spent (\d+) on (\w+)", user_message)

        if match:
            amount = float(match.group(1))
            category = match.group(2)
            description = category
            date = datetime.now().strftime("%Y-%m-%d")

            cursor.execute(
                "INSERT INTO expenses (amount, category, description, date) VALUES (?, ?, ?, ?)",
                (amount, category, description, date)
            )
            conn.commit()

            reply = f"Expense recorded: {amount} on {category}"

        else:
            reply = "Use format: I spent 500 on food"

    # Show total expenses
    elif "show expenses" in user_message or "total" in user_message:
        cursor.execute("SELECT SUM(amount) FROM expenses")
        total = cursor.fetchone()[0]

        if total:
            reply = f"Total expenses: {total}"
        else:
            reply = "No expenses recorded"

    # Show all expenses
    elif "show all" in user_message:
        cursor.execute("SELECT category, amount FROM expenses")
        rows = cursor.fetchall()

        if rows:
            reply = ""
            for r in rows:
                reply += f"{r[0]} - {r[1]}\n"
        else:
            reply = "No expenses found"

    # Category totals
    elif "food expenses" in user_message or "transport expenses" in user_message:
        category = user_message.split()[0]

        cursor.execute(
            "SELECT SUM(amount) FROM expenses WHERE category=?",
            (category,)
        )
        total = cursor.fetchone()[0]

        if total:
            reply = f"Total {category} expenses: {total}"
        else:
            reply = f"No {category} expenses recorded"

    # Clear all expenses
    elif "clear expenses" in user_message:
        cursor.execute("DELETE FROM expenses")
        conn.commit()
        reply = "All expenses cleared"

    else:
        reply = "Sorry, I didn't understand."

    conn.close()

    return jsonify({"reply": reply})


if __name__ == "__main__":
    create_table()
    app.run(debug=True)