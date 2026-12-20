# Minimal Expense Tracker

A lightweight full-stack expense tracker built to practice REST APIs, SQL aggregations, and vanilla JavaScript DOM manipulation.

## Tech Stack
- **Backend:** Python, Flask, Flask-CORS
- **Database:** SQLite (includes MySQL-compatible `schema.sql`)
- **Frontend:** HTML, CSS, JavaScript (`fetch()` API)

## Features
- Add and delete expenses with category and date
- Real-time total spending using SQL `SUM()`
- Monthly summary breakdown using SQL `GROUP BY` and `SUM()`
- REST API endpoints: `GET /expenses`, `POST /expenses`, `DELETE /expenses/<id>`

## Run Locally
```bash
pip install -r requirements.txt
python app.py