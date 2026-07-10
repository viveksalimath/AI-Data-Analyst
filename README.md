# AI Data Analyst

A starter project for an AI-powered data analyst that can ingest CSV/Excel files, clean them, generate SQL-like queries, and return insights.

## Features
- Upload CSV or Excel files
- Clean the data automatically
- Answer simple natural-language questions
- Generate a SQL query plan for grouped analysis

## Screenshot

![AI Data Analyst Screenshot](screenshot.png)

## Installation

1.  **Clone the repository**

2.  **Create and activate a virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate
```

3.  **Install dependencies**
```bash
pip install -r requirements.txt
```

## Running the Application

This project includes two web interfaces: a FastAPI-based UI and a Streamlit app.

### FastAPI Web UI

To run the main web application:
```bash
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000.

### Streamlit Dashboard

To run the Streamlit dashboard:
```bash
streamlit run app/streamlit_app.py
```

## Test

```bash
python -m pytest -q
```
