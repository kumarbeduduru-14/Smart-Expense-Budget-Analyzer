# SpendWise — Smart Expense & Budget Analyzer

SpendWise is a web-based personal finance application built with Python, Flask, SQLite, HTML, CSS, JavaScript and Chart.js. It helps users record expenses, monitor a monthly budget and understand spending patterns.

## Features
- Add expenses with title, amount, category, date and notes
- View and delete transaction records
- Monthly spending, budget remaining and transaction summaries
- Set a monthly budget with 80% and 100% warning states
- Category-wise spending doughnut chart
- Monthly spending trend bar chart
- Export transaction history as CSV
- SQLite database for persistent local storage

## Technologies
- Python and Flask — backend and routing
- SQLite — relational data storage
- HTML and CSS — user interface
- JavaScript and Chart.js — interactive data visualization

## Run locally
1. Install Python 3.10 or later.
2. Clone or download this repository.
3. Open a terminal in the project folder.
4. Create and activate a virtual environment (recommended).
5. Install dependencies: `pip install -r requirements.txt`
6. Start the app: `python app.py`
7. Open `http://127.0.0.1:5000` in your browser.

The SQLite database (`expenses.db`) is created automatically on first run. It is intentionally excluded from Git.

## Project structure
```text
Smart-Expense-Budget-Analyzer/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── static/
│   └── style.css
└── templates/
    ├── index.html
    └── transactions.html
```

## Notes
This is an educational demonstration project. It stores data locally and is not intended to provide financial advice or secure multi-user account management.
