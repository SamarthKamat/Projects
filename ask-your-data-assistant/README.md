# Ask Your Data Assistant

**What it does:** You ask a business question in English. An AI agent writes the SQL, runs it, fixes its own
errors, and answers in simple English.

**Live app:** [ask-your-data-assistant.onrender.com](https://ask-your-data-assistant.onrender.com) (the first load can take about 30 seconds)

**Tools:** Python, Gemini API, SQLite, Streamlit

![App screenshot](screenshot.png)

## How it works

1. Gemini gets the question and the table descriptions, and writes a SQL query.
2. The app runs the query on a **read-only** database, so nothing can be changed or deleted.
3. If the query fails or finds nothing, the error goes back to Gemini, which tries again (up to 3 tries).
4. Gemini turns the result into a short answer. The app also shows the table and the SQL, so you can check it.

If the data cannot answer the question, the agent says so.

## Test results

| Test | Correct |
|---|---|
| First version, 20 questions | 17 |
| After fixes, same 20 questions | 20 |
| 10 new questions, not used for any fix | 10 |

One of the first 3 failures was a real mistake: the prompt made the agent turn a rating into a percentage.
The other 2 were faults in my checker, which rejected "São Paulo" because it expected "SP".

**Limits:** These are fairly simple questions on 2 tables. The checker tests the query result, not the wording of
the answer. The agent never needed its retry step in this test, so I checked that step separately with a wrong column name.

## Run it

1. Get a free key from [Google AI Studio](https://aistudio.google.com/apikey).
2. In the Windows Command Prompt, run `setx GEMINI_API_KEY "your-key"`, then open a new window.
   Never put the key in your code or on GitHub.
3. Put `orders_clean.csv` from the [Late Delivery project](../late-delivery-dashboard) in the `data` folder.
4. Run:

```
pip install -r requirements.txt
python setup_database.py
streamlit run app.py
```

`python evaluate.py` repeats the 30-question test.

## Files
- `agent.py`: the agent (start here)
- `gemini.py`: calls the Gemini API
- `app.py`: the web page
- `setup_database.py`: creates the database
- `evaluate.py` and `test_questions.csv`: the accuracy test
