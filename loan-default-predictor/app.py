"""Web page: enter loan details, see the risk band and the reasons."""
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from features import FEATURES, describe, risk_band
from gemini import ask_gemini

saved = joblib.load(Path(__file__).parent / "model" / "model.joblib")
model, limits = saved["model"], saved["limits"]


def get_reasons(applicant):
    """Logistic regression adds up weight x value, so we can see what each input added."""
    scaled = model[:-1].transform(applicant)[0]
    effects = pd.Series(scaled * model[-1].coef_[0], index=list(FEATURES))
    biggest = effects.abs().sort_values(ascending=False).index[:3]
    return [f"{describe(name, applicant[name].iloc[0])} ({'raises' if effects[name] > 0 else 'lowers'} the risk)"
            for name in biggest]


st.title("Loan Default Predictor")
st.caption("For working applicants. Student project, not for real lending decisions.")

with st.form("loan"):
    left, right = st.columns(2)
    score_1 = left.slider("Credit bureau score 1 (higher is better)", 0.0, 1.0, 0.55)
    score_2 = right.slider("Credit bureau score 2 (higher is better)", 0.0, 1.0, 0.50)
    loan = left.number_input("Loan amount", min_value=1000, value=500000, step=10000)
    price = right.number_input("Price of the item being bought", min_value=1000, value=450000, step=10000)
    income = left.number_input("Income", min_value=1000, value=150000, step=5000)
    payment = right.number_input("Loan payment (same period as income)", min_value=100, value=25000, step=1000)
    years = left.number_input("Years in current job", 0.0, 50.0, 4.0)
    education = right.checkbox("Higher education")
    car = left.checkbox("Owns a car")
    house = right.checkbox("Owns a house", value=True)
    submitted = st.form_submit_button("Check risk")

if submitted:
    applicant = pd.DataFrame([{
        "credit_score_1": score_1,
        "credit_score_2": score_2,
        "loan_amount": loan,
        "loan_to_price": loan / price,
        "payment_to_income": payment / income,
        "years_employed": years,
        "higher_education": int(education),
        "owns_car": int(car),
        "owns_house": int(house),
    }])[list(FEATURES)]

    band = risk_band(model.predict_proba(applicant)[0, 1], limits)
    past_rate = saved["default_rate_by_band"][band]
    reasons = get_reasons(applicant)

    show = {"Low": st.success, "Medium": st.warning, "High": st.error}[band]
    show(f"{band} risk. In testing, {past_rate:.1%} of customers in this group defaulted.")

    st.subheader("Main reasons, compared with an average applicant")
    for reason in reasons:
        st.write("- " + reason)

    # The model makes the decision. Gemini only rewrites its reasons in simple English.
    try:
        st.info(ask_gemini(
            "Write a 2-sentence note for a loan officer in simple English. "
            "Use only these facts and do not add any others or suggest a decision.\n"
            f"Risk band: {band}\nReasons: {'; '.join(reasons)}"
        ))
    except Exception:
        st.caption("The AI note is not available right now. The result above does not depend on it.")
