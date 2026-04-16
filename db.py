import sqlite3
from sqlite3 import Connection
from datetime import date
from models import Expense

DB_PATH = "expenses.db"

def get_connection(path: str = DB_PATH) -> Connection:
    return sqlite3.connect(path)

def init_db(path: str = DB_PATH) -> None:
    with get_connection(path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                note TEXT,
                date TEXT NOT NULL
            )
        """)

def row_to_expense(row: tuple) -> Expense:
    expense_id, amount, category, note, date_text = row
    return Expense(
        id=expense_id,
        amount=amount,
        category=category,
        note=note,
        date=date.fromisoformat(date_text)
    )

def create_expense(conn: Connection, amount: float, category: str, note: str, expense_date: date) -> int:
    cursor = conn.execute(
        "INSERT INTO expenses (amount, category, note, date) VALUES (?, ?, ?, ?)",
        (amount, category, note, expense_date.isoformat())
    )
    conn.commit()
    return cursor.lastrowid

def get_expense(conn: Connection, expense_id: int) -> Expense | None:
    row = conn.execute(
        "SELECT id, amount, category, note, date FROM expenses WHERE id = ?",
        (expense_id,)
    ).fetchone()
    return row_to_expense(row) if row else None

def update_expense(conn: Connection, expense: Expense) -> None:
    conn.execute(
        """
        UPDATE expenses
        SET amount = ?, category = ?, note = ?, date = ?
        WHERE id = ?
        """,
        (expense.amount, expense.category, expense.note, expense.date.isoformat(), expense.id)
    )
    conn.commit()

def delete_expense(conn: Connection, expense_id: int) -> None:
    conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()

def fetch_all_expenses(conn: Connection) -> list[Expense]:
    rows = conn.execute(
        "SELECT id, amount, category, note, date FROM expenses ORDER BY date"
    ).fetchall()
    return [row_to_expense(row) for row in rows]