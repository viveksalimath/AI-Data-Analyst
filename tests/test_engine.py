import os
import tempfile
import unittest

from app.engine import clean_dataframe, generate_sql, query_dataset


class EngineTests(unittest.TestCase):
    def test_clean_dataframe_standardizes_columns(self):
        rows = [{"Product Name": "  Phone ", "Sales Amount": "10", "Region": "North"}]
        cleaned = clean_dataframe(rows)

        self.assertEqual(cleaned[0]["product_name"], "Phone")
        self.assertEqual(cleaned[0]["sales_amount"], "10")

    def test_generate_sql_uses_grouping_for_by_questions(self):
        sql = generate_sql("show sales by region", ["sales_amount", "region"])
        self.assertIn("GROUP BY", sql)
        self.assertIn("region", sql)

    def test_query_dataset_returns_rows(self):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as handle:
            temp_path = handle.name

        try:
            with open(temp_path, "w", encoding="utf-8") as handle:
                handle.write("region,sales_amount\nNorth,10\nNorth,20\n")
            rows = query_dataset(temp_path, "show sales by region")
            self.assertGreaterEqual(len(rows), 1)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


if __name__ == "__main__":
    unittest.main()
