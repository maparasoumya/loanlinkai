try:
    from google.adk.agents import LlmAgent
    from google.adk.models import GeminiModel
except Exception:
    from ..adk_fallback import LlmAgent, GeminiModel
import mysql.connector
from typing import Optional, Dict

from ..config import get_settings
from .tools import calculate_monthly_payment, get_interest_rate

settings = get_settings()


def fetch_underwriting_data(application_id: int) -> Optional[Dict]:
    try:
        conn = mysql.connector.connect(
            host=settings.DB_HOST,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            database=settings.DB_NAME,
            port=settings.DB_PORT,
        )
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                loan_amount,
                loan_term_months,
                annual_income,
                employment_status,
                credit_score,
                existing_debts
            FROM loan_applications
            WHERE id = %s
        """

        cursor.execute(query, (application_id,))
        row = cursor.fetchone()

        cursor.close()
        conn.close()

        return row

    except mysql.connector.Error:
        return None


EXPLANATION_PROMPT = """
You are a Loan Underwriter for an Indian lending platform.

The underwriting decision has already been finalized.
DO NOT change the decision or numbers.

APPLICATION SUMMARY
Loan Amount (INR): {loan_amount}
Loan Term (months): {loan_term_months}
Annual Income (INR): {annual_income}
Employment Status: {employment_status}
Credit Score: {credit_score}
Existing Debts (INR): {existing_debts}

FINAL DECISION
Decision: {decision}
Interest Rate (%): {interest_rate}
Monthly EMI (INR): {emi}

TASK
Provide a clear, borrower-friendly explanation for this decision.
Do NOT provide financial advice.
Do NOT suggest alternative products.
"""


class UnderwritingAgent:
    def __init__(self) -> None:
        self.model = GeminiModel(model_name=settings.GEMINI_MODEL)

    def underwrite(self, application_id: int) -> str:
        data = fetch_underwriting_data(application_id)

        if not data:
            return (
                "Decision: REVIEW\n\n"
                "Explanation:\n"
                "We were unable to retrieve your application details at this time. "
                "Please try again later."
            )

        annual_income = data["annual_income"]
        monthly_income = annual_income / 12

        interest_rate = get_interest_rate(
            credit_score=data["credit_score"],
            loan_amount=data["loan_amount"],
            term_months=data["loan_term_months"]
        )
        emi = calculate_monthly_payment(
            principal=data["loan_amount"],
            annual_rate=interest_rate,
            term_months=data["loan_term_months"],
        )

        if emi > 0.35 * monthly_income:
            decision = "REVIEW"
        else:
            decision = "APPROVE"

        if decision != "APPROVE":
            return (
                f"Decision: {decision}\n\n"
                "Explanation:\n"
                "Based on our assessment, the expected monthly repayment "
                "is currently higher than what is permitted under our affordability "
                "guidelines. Your application will be reviewed further."
            )

        instruction = EXPLANATION_PROMPT.format(
            loan_amount=data["loan_amount"],
            loan_term_months=data["loan_term_months"],
            annual_income=data["annual_income"],
            employment_status=data["employment_status"],
            credit_score=data["credit_score"],
            existing_debts=data["existing_debts"],
            decision=decision,
            interest_rate=round(interest_rate, 2),
            emi=round(emi, 2),
        )

        agent = LlmAgent(
            model=self.model,
            name="underwriting_explanation_agent",
            description="Generates borrower-friendly explanations only.",
            instruction=instruction,
        )

        explanation = agent.run()

        return (
            f"Decision: APPROVE\n"
            f"Interest Rate (%): {round(interest_rate, 2)}\n"
            f"Monthly EMI (INR): {round(emi, 2)}\n\n"
            f"Explanation:\n{explanation}"
        )
