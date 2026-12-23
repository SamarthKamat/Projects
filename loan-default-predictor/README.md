# Loan Default Predictor

**What it does:** You enter a loan application. The app shows Low, Medium or High risk and the main reasons,
and Gemini writes a short note in simple English.

**Live app:** [loan-default-predictor-n6wp.onrender.com](https://loan-default-predictor-n6wp.onrender.com) (the first load can take about 30 seconds)

**Tools:** Python, scikit-learn, Gemini API, Streamlit

**Data:** [Home Credit Default Risk](https://www.kaggle.com/c/home-credit-default-risk) from Kaggle, main table only.
252,137 working applicants, of whom 8.7% defaulted.

![App screenshot](screenshot.png)

## Results

| Model | AUC (validation data) |
|---|---|
| Logistic regression | 0.732 |
| Random forest | 0.732 |

The models tied, so I chose logistic regression because it is easier to explain.
On test data it had never seen, its AUC was **0.731**.

| Risk band | Share of applicants | Actually defaulted (test data) |
|---|---|---|
| Low | about 50% | 3.5% |
| Medium | about 30% | 9.5% |
| High | about 20% | 20.4% |

High-risk applicants defaulted about 6 times as often as low-risk ones. The High band is about 20% of applicants
but contains 47% of all defaulters.

## Choices I made
- **Accuracy is misleading here.** Approving everyone would be 91.3% accurate and catch no defaulters. I used AUC and recall.
- **Age and gender are left out**, for fairness.
- **Only working applicants are used.** People who are not working (mostly pensioners) have no job length in the data.
- **The model gives the risk, not Gemini.** Gemini only rewrites the model's reasons.

**Limits:** It misses about half of the defaulters. It uses 9 inputs from one table. It is not for real lending.

## Run it

The trained model is included, so you can start the app without downloading the data.

1. Get a free key from [Google AI Studio](https://aistudio.google.com/apikey).
2. In the Windows Command Prompt, run `setx GEMINI_API_KEY "your-key"`, then open a new window.
   Never put the key in your code or on GitHub.
3. Run:

```
pip install -r requirements.txt
streamlit run app.py
```

Without a key, the app still shows the risk and reasons, but not the AI note.

To train again, put `application_train.csv` from Kaggle in a `data` folder and run `python train.py`.

## Files
- `train.py`: cleans the data, compares the models and saves one (start here)
- `features.py`: the 9 inputs and the risk bands
- `app.py`: the web page
- `gemini.py`: calls the Gemini API
- `model/`: the saved model and its results
