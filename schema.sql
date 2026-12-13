-- Database schema for the Expense Tracker
CREATE TABLE IF NOT EXISTS categories (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS expenses (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title        TEXT    NOT NULL,
    amount       REAL    NOT NULL CHECK (amount > 0),
    category_id  INTEGER NOT NULL,
    expense_date TEXT    NOT NULL,           -- format: YYYY-MM-DD
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

INSERT OR IGNORE INTO categories (name) VALUES
    ('Food'), ('Travel'), ('Shopping'), ('Bills'), ('Education'), ('Other');