from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse

from app.engine import query_dataset

app = FastAPI(title="AI Data Analyst", version="0.1.0")


@app.get("/", response_class=HTMLResponse)
def read_root() -> str:
    return """
    <!doctype html>
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>AI Data Analyst</title>
        <style>
          body { font-family: Arial, sans-serif; margin: 2rem auto; max-width: 760px; line-height: 1.5; }
          form { border: 1px solid #ddd; padding: 1.2rem; border-radius: 8px; }
          input, textarea, button { width: 100%; padding: 0.7rem; margin-top: 0.6rem; }
          button { background: #2563eb; color: white; border: none; border-radius: 6px; cursor: pointer; }
          .hint { color: #666; font-size: 0.95rem; }
        </style>
      </head>
      <body>
        <h1>AI Data Analyst</h1>
        <p>Upload a CSV file and ask a business question.</p>
        <form action="/analyze" method="post" enctype="multipart/form-data">
          <label for="file">Choose CSV file</label>
          <input id="file" name="file" type="file" accept=".csv" required />

          <label for="question">Question</label>
          <input id="question" name="question" type="text" value="show sales by region" required />

          <button type="submit">Analyze</button>
        </form>
        <p class="hint">Example: “show sales by region” or “show top products”</p>
      </body>
    </html>
    """


@app.post("/analyze", response_class=HTMLResponse)
async def analyze(
    request: Request,
    file: UploadFile = File(...),
    question: str = Form("show sales by region"),
):
    import os
    import tempfile

    contents = await file.read()
    suffix = os.path.splitext(file.filename or "data.csv")[1]
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp_file:
        temp_file.write(contents)
        temp_path = temp_file.name

    try:
        rows = query_dataset(temp_path, question)
        if rows and len(rows) > 1:
            headers = rows[0]
            rows_html = "".join(
                f"<tr>{''.join(f'<td>{value}</td>' for value in row)}</tr>" for row in rows[:10]
            )
            table_html = f"""
            <table>
              <thead><tr>{''.join(f'<th>{header}</th>' for header in headers)}</tr></thead>
              <tbody>{rows_html}</tbody>
            </table>
            """
        else:
            table_html = f"<p>No results found or data is not structured as expected.</p><p>{rows}</p>"

        return f"""
        <!doctype html>
        <html lang="en">
          <head>
            <meta charset="utf-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1" />
            <title>Analysis Result</title>
            <style>
              body {{ font-family: Arial, sans-serif; margin: 2rem auto; max-width: 760px; }}
              table {{ border-collapse: collapse; width: 100%; margin-top: 1rem; }}
              th, td {{ border: 1px solid #ddd; padding: 0.6rem; text-align: left; }}
              th {{ background: #f5f5f5; }}
              a {{ color: #2563eb; }}
            </style>
          </head>
          <body>
            <h1>Analysis Result</h1>
            <p><strong>Question:</strong> {question}</p>
            {table_html}
            <p><a href="/">Upload another file</a></p>
          </body>
        </html>
        """
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
