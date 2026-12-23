"""Sends one message to the Gemini API and returns the reply."""
import os
import time

import requests

URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
MODEL = "gemini-3.5-flash-lite"


def ask_gemini(prompt):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("Set the GEMINI_API_KEY environment variable first.")

    for attempt in range(4):
        response = requests.post(
            URL,
            headers={"Authorization": f"Bearer {key}"},
            json={"model": MODEL, "temperature": 0, "messages": [{"role": "user", "content": prompt}]},
            timeout=60,
        )
        # 429 = too many requests, 503 = server busy. Wait a little and try again.
        if response.status_code in (429, 503) and attempt < 3:
            time.sleep(5 * 2 ** attempt)
            continue
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()
