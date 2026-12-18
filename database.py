import sqlite3
from pathlib import Path

DB_NAME = "expenses.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        description TEXT,
        expense_date TEXT NOT NULL
    )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS budgets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        month TEXT UNIQUE NOT NULL,
        amount REAL NOT NULL
    )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS incomes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amount REAL NOT NULL CHECK(amount > 0),
        source TEXT NOT NULL,
        income_date TEXT NOT NULL
    )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS savings_goals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        target_amount REAL NOT NULL CHECK(target_amount > 0),
        saved_amount REAL NOT NULL DEFAULT 0,
        deadline TEXT
    )""")
    conn.commit()
    conn.close()


def add_expense(amount, category, description, expense_date):
    with connect_db() as conn:
        conn.execute("INSERT INTO expenses (amount, category, description, expense_date) VALUES (?, ?, ?, ?)",
                     (amount, category, description, expense_date))


def get_all_expenses():
    with connect_db() as conn:
        return conn.execute("SELECT * FROM expenses ORDER BY expense_date DESC, id DESC").fetchall()


def update_expense(expense_id, amount, category, description, expense_date):
    with connect_db() as conn:
        conn.execute("UPDATE expenses SET amount=?, category=?, description=?, expense_date=? WHERE id=?",
                     (amount, category, description, expense_date, expense_id))


def delete_expense(expense_id):
    with connect_db() as conn:
        conn.execute("DELETE FROM expenses WHERE id=?", (expense_id,))


def get_total_expenses():
    with connect_db() as conn:
        result = conn.execute("SELECT SUM(amount) FROM expenses").fetchone()[0]
        return result or 0


def set_monthly_budget(month, amount):
    with connect_db() as conn:
        conn.execute("""INSERT INTO budgets (month, amount) VALUES (?, ?)
                      ON CONFLICT(month) DO UPDATE SET amount=excluded.amount""", (month, amount))


def get_monthly_budget(month):
    with connect_db() as conn:
        result = conn.execute("SELECT amount FROM budgets WHERE month=?", (month,)).fetchone()
        return result[0] if result else 0


def add_income(amount, source, income_date):
    with connect_db() as conn:
        conn.execute("INSERT INTO incomes (amount, source, income_date) VALUES (?, ?, ?)",
                     (amount, source, income_date))


def get_all_incomes():
    with connect_db() as conn:
        return conn.execute("SELECT id, amount, source, income_date FROM incomes ORDER BY income_date DESC, id DESC").fetchall()


def delete_income(income_id):
    with connect_db() as conn:
        conn.execute("DELETE FROM incomes WHERE id=?", (income_id,))


def add_goal(name, target_amount, deadline=None):
    with connect_db() as conn:
        conn.execute("INSERT INTO savings_goals (name, target_amount, deadline) VALUES (?, ?, ?)",
                     (name, target_amount, deadline))


def get_all_goals():
    with connect_db() as conn:
        return conn.execute("SELECT id, name, target_amount, saved_amount, deadline FROM savings_goals ORDER BY id DESC").fetchall()


def add_goal_savings(goal_id, amount):
    with connect_db() as conn:
        conn.execute("UPDATE savings_goals SET saved_amount = saved_amount + ? WHERE id=?",
                     (amount, goal_id))


def delete_goal(goal_id):
    with connect_db() as conn:
        conn.execute("DELETE FROM savings_goals WHERE id=?", (goal_id,))


def get_all_budgets():
    """Return all saved monthly budgets as (id, month, amount)."""
    with connect_db() as conn:
        return conn.execute(
            "SELECT id, month, amount FROM budgets ORDER BY month DESC, id DESC"
        ).fetchall()
