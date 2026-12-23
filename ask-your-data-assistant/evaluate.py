"""Asks 30 test questions and checks each result against SQL I wrote myself."""
import csv
from pathlib import Path

import pandas as pd

from agent import ask, run_sql

HERE = Path(__file__).parent


def same(expected, actual):
    """Numbers may differ slightly because of rounding. Text must match."""
    try:
        return abs(float(expected) - float(actual)) <= max(0.05, abs(float(expected)) * 0.001)
    except (TypeError, ValueError):
        return str(expected).strip().lower() == str(actual).strip().lower()


def is_correct(expected_sql, table):
    if expected_sql == "CANNOT_ANSWER":
        return table is None
    if table is None:
        return False
    # The answer must be in the first row. For states, the code or the full name is fine.
    expected = run_sql(expected_sql).iloc[0]
    return any(same(e, a) for e in expected for a in table.iloc[0])


rows = []
with open(HERE / "test_questions.csv", encoding="utf-8") as file:
    for test in csv.DictReader(file):
        result = ask(test["question"])
        correct = is_correct(test["expected_sql"], result["table"])
        rows.append({"question": test["question"], "correct": correct, "errors_hit": len(result["errors"]),
                     "agent_sql": " ".join((result["sql"] or "").split()), "answer": result["answer"]})
        print("PASS" if correct else "FAIL", "-", test["question"])

results = pd.DataFrame(rows)
results.to_csv(HERE / "test_results.csv", index=False)
print(f"\n{results['correct'].sum()} of {len(results)} correct. Details are in test_results.csv")
