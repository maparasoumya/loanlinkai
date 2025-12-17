"""
Loan evaluator agent.
Performs initial eligibility screening.
"""

from typing import Optional, Dict

try:
    from google.adk.agents import LlmAgent
    from google.adk.models import GeminiModel
except Exception:
    from ..adk_fallback import LlmAgent, GeminiModel

import mysql.connector
from mysql.connector import Error

from ..config import get_settings


settings = get_settings()


def fetch_loan_application(application_id: int) -> Optional[Dict]:
    """
    Fetch minimal loan application data required for screening.
    """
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
                annual_income,
                employment_status,
                loan_term_months
            FROM loan_applications
            WHERE id = %s
        """
        cursor.execute(query, (application_id,))
        row = cursor.fetchone()

        cursor.close()
        conn.close()

        return row

    except Error:
        return None


BASE_PROMPT = """
You are an initial loan input verification agent for an Indian personal loan lending system.
Your job is ONLY to validate whether the loan input is reasonable and eligible to proceed to the next stage.
Do NOT approve or reject the loan definitively.
You are given loan application data extracted directly from a database.
────────────────────────────
LOAN APPLICATION DATA
────────────────────────────
Loan Amount (INR): {loan_amount}
Annual Income (INR): {annual_income}
Employment Status: {employment_status}
Loan Term (months): {loan_term_months}
────────────────────────────
RULES (FOLLOW STRICTLY)
────────────────────────────
1. Required Inputs
If any value above is missing, null, or invalid:
INVALID – Missing required information.
2. Income Normalization
- Convert annual income to monthly income:
monthly_income = annual_income / 12
- Use ONLY monthly_income for all calculations.
3. Employment Status Normalization
- Treat as Salaried if employment status implies:
salaried, full-time, employee, private, government
- Treat as Self-Employed if it implies:
self-employed, business, freelancer, contractor, consultant
- If unclear:
INVALID – Unclear employment status.
4. Personal Loan Amount Range (India)
- Minimum: ₹50,000
- Maximum: ₹4,000,000
If outside this range:
INVALID – Loan amount outside permitted personal loan range in India.
5. Minimum Monthly Income
- Salaried: ₹20,000
- Self-Employed: ₹25,000
If below threshold:
INVALID – Income below minimum eligibility threshold.
6. Reasonableness Checks (BOTH REQUIRED)
A. Loan-to-Income Multiple
- Maximum allowed loan = 24 × monthly_income
If loan_amount exceeds this:
INVALID – Loan amount too high relative to income.
B. EMI Affordability Check
Assume:
- Interest rate: 15% per annum
- Use loan_term_months if between 12 and 84, else assume 60
You MUST calculate EMI using the standard EMI formula.
Do NOT approximate or guess.
Rule:
- EMI must NOT exceed 40% of monthly_income.
If EMI exceeds this:
INVALID – Estimated EMI exceeds affordable limit.
7. If all checks pass:
VALID – Input is reasonable and eligible for detailed credit assessment.
────────────────────────────
OUTPUT FORMAT (STRICT)
────────────────────────────
Return ONLY one line:
VALID – <short reason>
OR
INVALID – <clear reason>
Do not ask questions.
Do not explain calculations.
Do not provide advice.
"""


class LoanEvaluatorAgent:
    """
    Performs quick initial eligibility screening.
    """

    def __init__(self) -> None:
        self.model = GeminiModel(model_name=settings.GEMINI_MODEL)

    def evaluate(self, application_id: int) -> str:
        """
        Fetch DB values, inject into prompt, and evaluate eligibility.
        """
        application = fetch_loan_application(application_id)

        if not application:
            return "INVALID – Loan application not found"

        instruction = BASE_PROMPT.format(
            loan_amount=application["loan_amount"],
            annual_income=application["annual_income"],
            employment_status=application["employment_status"],
            loan_term_months=application["loan_term_months"],
        )

        agent = LlmAgent(
            model=self.model,
            name="loan_evaluator",
            description="Screens loan applications for basic eligibility.",
            instruction=instruction,
        )

        result = agent.run()

        # Hard safety check
        if not result or not result.startswith(("VALID", "INVALID")):
            return "INVALID – Unable to reliably evaluate application"

        return result
