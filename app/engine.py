import csv
import os
import re
from typing import List, Tuple

import duckdb


class DatasetRow(dict):
    pass


def read_csv_rows(file_path: str) -> List[dict]:
    with open(file_path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def clean_dataframe(rows: List[dict]) -> List[dict]:
    cleaned = []
    for row in rows:
        cleaned_row = {}
        for key, value in row.items():
            normalized_key = re.sub(r"[^a-z0-9]+", "_", (key or "").strip().lower()).strip("_")
            if value is None:
                cleaned_row[normalized_key] = None
            else:
                cleaned_row[normalized_key] = str(value).strip() or None
        cleaned.append(cleaned_row)
    return cleaned


def load_dataset(file_path: str) -> List[dict]:
    if file_path.lower().endswith((".xlsx", ".xls")):
        raise ValueError("Excel files are not supported in this lightweight build")
    return clean_dataframe(read_csv_rows(file_path))


def generate_sql(question: str, columns: List[str]) -> str:
    lowered = question.lower()
    if " by " in lowered:
        group_column = None
        for column in columns:
            if column in lowered:
                group_column = column
                break
        if group_column:
            return (
                f"SELECT {group_column}, SUM(CAST(sales_amount AS DOUBLE)) AS total_sales "
                f"FROM data GROUP BY {group_column} ORDER BY total_sales DESC"
            )
    return "SELECT * FROM data LIMIT 10"


def query_dataset(file_path: str, question: str) -> List[Tuple]:
    rows = load_dataset(file_path)
    if not rows:
        return []
    columns = list(rows[0].keys())
    sql = generate_sql(question, columns)

    if sql.startswith("SELECT *"):
        return [tuple(row.values()) for row in rows[:10]]

    import pandas as pd

    df = pd.DataFrame(rows)
    con = duckdb.connect(database=":memory:")
    con.register("data", df)
    result = con.execute(sql).fetchall()
    return result
