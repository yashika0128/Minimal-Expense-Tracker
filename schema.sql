-- ============================================================
-- Expense Tracker - database schema
-- This file uses standard MySQL-compatible syntax so you can
-- study it or paste it into MySQL Workbench / phpMyAdmin.
-- (app.py creates the same table in SQLite automatically.)
-- ============================================================

CREATE TABLE IF NOT EXISTS expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,      -- unique number, added automatically
    title VARCHAR(200) NOT NULL,            -- what the money was spent on
    amount DECIMAL(10, 2) NOT NULL,         -- e.g. 12.50 (10 digits, 2 after the point)
    category VARCHAR(50) NOT NULL,          -- Food, Transport, etc.
    date DATE NOT NULL                      -- the day of the expense
);

-- Handy extra query: total spending across all rows
-- SELECT SUM(amount) AS total FROM expenses;
