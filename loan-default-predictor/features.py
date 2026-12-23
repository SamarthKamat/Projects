"""The 9 inputs used by the model. Both train.py and app.py use these names."""

FEATURES = {
    "credit_score_1": "Credit bureau score 1",
    "credit_score_2": "Credit bureau score 2",
    "loan_amount": "Loan amount",
    "loan_to_price": "Loan compared with item price",
    "payment_to_income": "Loan payment compared with income",
    "years_employed": "Years in current job",
    "higher_education": "Higher education",
    "owns_car": "Owns a car",
    "owns_house": "Owns a house",
}


def risk_band(score, limits):
    """Turn a risk score into Low, Medium or High."""
    if score >= limits["high"]:
        return "High"
    if score >= limits["medium"]:
        return "Medium"
    return "Low"


def describe(name, value):
    """Describe one input using the applicant's own value."""
    label = FEATURES[name]
    if name in ("higher_education", "owns_car", "owns_house"):
        return f"{label}: {'yes' if value else 'no'}"
    if name in ("loan_to_price", "payment_to_income"):
        return f"{label}: {value:.0%}"
    if name == "loan_amount":
        return f"{label}: {value:,.0f}"
    return f"{label}: {value:g}"
