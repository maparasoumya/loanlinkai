from typing import Dict, Any


def calculate_monthly_payment(
    principal: float,
    annual_rate: float,
    term_months: int,
) -> float:
    """
    Calculate EMI (Equated Monthly Installment).
    """
    if term_months <= 0:
        return 0.0

    monthly_rate = (annual_rate / 100) / 12

    if monthly_rate == 0:
        return round(principal / term_months, 2)

    emi = principal * (
        monthly_rate * (1 + monthly_rate) ** term_months
    ) / ((1 + monthly_rate) ** term_months - 1)

    return round(emi, 2)


def calculate_dti_ratio(
    monthly_debt: float,
    monthly_income: float,
) -> float:
    """
    Calculate Debt-to-Income (DTI) ratio as a percentage.
    """
    if monthly_income <= 0:
        return 100.0

    return round((monthly_debt / monthly_income) * 100, 2)


def get_interest_rate(
    credit_score: int,
    loan_amount: float,
    term_months: int,
) -> float:
    """
    Determine interest rate based on credit score, loan amount, and tenure.
    """
    if credit_score >= 740:
        rate = 5.5
    elif credit_score >= 670:
        rate = 7.5
    elif credit_score >= 580:
        rate = 12.0
    else:
        rate = 18.0

    if loan_amount > 500_000:
        rate += 0.5

    if term_months > 60:
        rate += 1.0

    return round(rate, 2)


def assess_creditworthiness(
    credit_score: int,
    annual_income: float,
    existing_debts: float,
    employment_status: str,
) -> Dict[str, Any]:
    """
    Assess borrower credit risk using credit score, income, debts, and employment.
    """
    monthly_income = annual_income / 12
    dti = calculate_dti_ratio(existing_debts, monthly_income)

    risk_level = "low"
    risk_factors = []

    if credit_score < 580:
        risk_level = "high"
        risk_factors.append("Low credit score")
    elif credit_score < 670:
        risk_level = "medium"
        risk_factors.append("Moderate credit score")

    if dti > 43:
        risk_level = "high"
        risk_factors.append("High debt-to-income ratio")
    elif dti > 36 and risk_level != "high":
        risk_level = "medium"
        risk_factors.append("Elevated debt-to-income ratio")

    if employment_status.lower() == "unemployed":
        risk_level = "high"
        risk_factors.append("Unstable employment")

    if risk_level == "low":
        recommendation = "Low risk profile"
    elif risk_level == "medium":
        recommendation = "Requires further review"
    else:
        recommendation = "High risk profile"

    return {
        "risk_level": risk_level,
        "dti_ratio": dti,
        "risk_factors": risk_factors,
        "recommendation": recommendation,
    }
