"""The agent: writes SQL, runs it, fixes its own errors, then explains the answer."""
import sqlite3
import time
from pathlib import Path

import pandas as pd

from gemini import ask_gemini

DATABASE = Path(__file__).parent / "olist.db"
MAX_TRIES = 3
MAX_SECONDS = 10

TABLES = """
Table orders (one row per delivered order, January 2017 to August 2018):
  order_id, order_date, delivered_date, promised_date (dates as 'YYYY-MM-DD'),
  state_code (customer's state), order_value (in Brazilian Real),
  review_score (1 to 5, empty if not reviewed),
  delivery_days (days from order to delivery),
  delivery_status ('Late' or 'On time')
Table states:
  state_code, state_name (with accents, such as 'São Paulo'),
  region ('North', 'Northeast', 'Central-West', 'Southeast', 'South')
"""

SQL_PROMPT = """You write SQLite queries for a business user.
{tables}
Rules:
- Reply with one SELECT query only. No explanation.
- Only when the question asks for a percentage, show it from 0 to 100.
- Put the main answer in the first row.
- If these tables cannot answer the question, reply only: CANNOT_ANSWER

Question: {question}
{feedback}"""

ANSWER_PROMPT = """Answer the question in 1 or 2 simple sentences.
Use only the numbers in the result. Money is in Brazilian Real (R$).

Question: {question}
Result:
{result}"""


def run_sql(sql):
    """Run a query. The database is opened read-only, so nothing can be changed."""
    if not sql.lower().startswith(("select", "with")):
        raise ValueError("Only SELECT queries are allowed.")
    db = sqlite3.connect(f"{DATABASE.as_uri()}?mode=ro", uri=True)
    # Stop any query that runs longer than MAX_SECONDS
    deadline = time.time() + MAX_SECONDS
    db.set_progress_handler(lambda: time.time() > deadline, 100_000)
    try:
        return pd.read_sql(sql, db)
    finally:
        db.close()


def ask(question):
    """Returns the answer, the SQL, the result table, and any errors the agent fixed."""
    feedback = ""
    errors = []

    for _ in range(MAX_TRIES):
        # 1. Gemini writes the SQL
        reply = ask_gemini(SQL_PROMPT.format(tables=TABLES, question=question, feedback=feedback))
        sql = reply.replace("```sql", "").replace("```", "").strip()

        if "CANNOT_ANSWER" in sql:
            return {"answer": "This data cannot answer that question.", "sql": None, "table": None, "errors": errors}

        # 2. Run it. If it fails or finds nothing, tell Gemini why and try again.
        try:
            table = run_sql(sql)
            if table.empty:
                raise ValueError("The query returned no rows. Check the filter values.")
        except Exception as error:
            errors.append(str(error))
            feedback = f"Your last query was:\n{sql}\nIt failed with: {error}\nWrite a corrected query."
            continue

        # 3. Gemini explains the result
        answer = ask_gemini(ANSWER_PROMPT.format(question=question, result=table.head(20).to_string(index=False)))
        return {"answer": answer, "sql": sql, "table": table, "errors": errors}

    return {"answer": f"Sorry, I could not answer this after {MAX_TRIES} tries.", "sql": None, "table": None, "errors": errors}
