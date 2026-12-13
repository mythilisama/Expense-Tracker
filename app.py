"""
Expense Tracker - a command line app built with Python and SQL (SQLite).
Skills shown: Python (functions, loops, validation, exceptions),
SQL (JOIN, GROUP BY, SUM, ORDER BY).
"""
import os
import sqlite3
from datetime import date, datetime

# Always use files located next to this script, wherever you run it from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "expenses.db")
SCHEMA_FILE = os.path.join(BASE_DIR, "schema.sql")


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with open(SCHEMA_FILE, "r") as f:
        schema = f.read()
    with get_connection() as conn:
        conn.executescript(schema)


def show_categories(conn):
    rows = conn.execute("SELECT id, name FROM categories ORDER BY id").fetchall()
    for cid, name in rows:
        print(f"  {cid}. {name}")
    return {cid for cid, _ in rows}


def add_expense():
    title = input("Title: ").strip()
    if not title:
        print("Title cannot be empty.")
        return
    try:
        amount = float(input("Amount: "))
        if amount <= 0:
            raise ValueError
    except ValueError:
        print("Amount must be a positive number.")
        return

    with get_connection() as conn:
        print("Categories:")
        valid_ids = show_categories(conn)
        try:
            category_id = int(input("Choose category number: "))
        except ValueError:
            print("Invalid category.")
            return
        if category_id not in valid_ids:
            print("Category does not exist.")
            return

        d = input("Date (YYYY-MM-DD, press Enter for today): ").strip() or str(date.today())
        try:
            datetime.strptime(d, "%Y-%m-%d")
        except ValueError:
            print("Wrong date format.")
            return

        conn.execute(
            "INSERT INTO expenses (title, amount, category_id, expense_date) VALUES (?, ?, ?, ?)",
            (title, amount, category_id, d),
        )
    print("Expense added.")


def view_expenses():
    query = """
        SELECT e.id, e.title, e.amount, c.name, e.expense_date
        FROM expenses e
        JOIN categories c ON c.id = e.category_id
        ORDER BY e.expense_date DESC, e.id DESC
    """
    with get_connection() as conn:
        rows = conn.execute(query).fetchall()
    if not rows:
        print("No expenses yet.")
        return
    print(f"\n{'ID':<4}{'Title':<20}{'Amount':>10}  {'Category':<12}{'Date'}")
    print("-" * 62)
    for r in rows:
        print(f"{r[0]:<4}{r[1]:<20}{r[2]:>10.2f}  {r[3]:<12}{r[4]}")


def summary_by_category():
    query = """
        SELECT c.name, COUNT(e.id) AS items, SUM(e.amount) AS total
        FROM expenses e
        JOIN categories c ON c.id = e.category_id
        GROUP BY c.name
        ORDER BY total DESC
    """
    with get_connection() as conn:
        rows = conn.execute(query).fetchall()
    if not rows:
        print("No data to summarise.")
        return
    print(f"\n{'Category':<14}{'Items':>6}{'Total':>12}")
    print("-" * 32)
    for name, items, total in rows:
        print(f"{name:<14}{items:>6}{total:>12.2f}")
    print("-" * 32)
    print(f"{'Grand total':<20}{sum(r[2] for r in rows):>12.2f}")


def monthly_summary():
    query = """
        SELECT strftime('%Y-%m', expense_date) AS month, SUM(amount)
        FROM expenses
        GROUP BY month
        ORDER BY month DESC
    """
    with get_connection() as conn:
        rows = conn.execute(query).fetchall()
    if not rows:
        print("No data to summarise.")
        return
    print(f"\n{'Month':<10}{'Total':>12}")
    for month, total in rows:
        print(f"{month:<10}{total:>12.2f}")


def delete_expense():
    try:
        eid = int(input("Enter expense ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM expenses WHERE id = ?", (eid,))
    print("Deleted." if cur.rowcount else "No expense with that ID.")


def main():
    init_db()
    actions = {
        "1": add_expense,
        "2": view_expenses,
        "3": summary_by_category,
        "4": monthly_summary,
        "5": delete_expense,
    }
    while True:
        print("\n=== EXPENSE TRACKER ===")
        print("1. Add expense\n2. View all expenses\n3. Summary by category")
        print("4. Monthly summary\n5. Delete expense\n6. Exit")
        choice = input("Choose: ").strip()
        if choice == "6":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()