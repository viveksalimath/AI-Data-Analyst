import os
import sys
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from app.engine import load_dataset, query_dataset

st.set_page_config(page_title="AI Data Analyst", layout="wide")
st.title("AI Data Analyst")

uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])
question = st.text_input("Ask a business question", value="show sales by region")

if uploaded_file is not None:
    suffix = os.path.splitext(uploaded_file.name)[1] or ".csv"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp_file:
        temp_file.write(uploaded_file.read())
        temp_path = temp_file.name

    try:
        rows = load_dataset(temp_path)
        st.subheader("Preview")
        st.dataframe(rows[:10])

        result = query_dataset(temp_path, question)
        st.subheader("Answer")
        st.write(result)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
else:
    st.info("Upload a dataset to begin.")
