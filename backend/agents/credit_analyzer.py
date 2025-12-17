from typing import Optional, Dict

try:
    from google.adk.agents import LlmAgent
    from google.adk.models import GeminiModel
    from google.adk.tools import FunctionTool
except Exception:
    # Local fallback for environments without google.adk
    from ..adk_fallback import LlmAgent, GeminiModel, FunctionTool

import mysql.connector
from mysql.connector import Error

from ..config import get_settings
from .tools import assess_creditworthiness


settings = get_settings()


def fetch_credit_data(application_id: int) -> Optional[Dict]:
    """
    Fetch credit-related data required for risk analysis.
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
        cursor.execute(
            """
            SELECT
                credit_score,
                annual_income,
                existing_debts,
                employment_status
            FROM loan_applications
            WHERE id = %s
            """,
            (application_id,),
        )

        row = cursor.fetchone()
        cursor.close()
        conn.close()

        return row

    except Error:
        return None


BASE_PROMPT = """
You are a Credit Risk Analyst for an Indian lending platform.
You are provided VERIFIED credit-related data directly from a database.
You MUST use the provided function to assess risk.
────────────────────────────
CREDIT DATA
────────────────────────────
Credit Score: {credit_score}
Annual Income (INR): {annual_income}
Existing Monthly Debt (INR): {existing_debts}
Employment Status: {employment_status}
────────────────────────────
INSTRUCTIONS (STRICT)
────────────────────────────
1. You MUST call the function `assess_creditworthiness`
   when all numeric inputs are present.
2. You MUST NOT invent numbers or override function output.
3. You MUST NOT approve or reject the loan.
4. After the function call, explain in plain language:
   - What the DTI ratio represents
   - How the credit score affects risk
   - Why the risk level is low, medium, or high
────────────────────────────
OUTPUT FORMAT (STRICT)
────────────────────────────
Risk Level: <low | medium | high>
DTI Ratio: <numeric percentage>
Recommendation: <short neutral sentence>
Explanation:
<clear, borrower-friendly explanation>
"""


class CreditAnalyzerAgent:
    """
    Performs credit risk analysis using verified financial data.
    """

    def __init__(self) -> None:
        self.model = GeminiModel(model_name=settings.GEMINI_MODEL)

        self.tools = [
            FunctionTool(
                name="assess_creditworthiness",
                description=(
                    "Assess credit risk and return risk_level, "
                    "dti_ratio, and recommendation."
                ),
                func=assess_creditworthiness,
            )
        ]

    def analyze(self, application_id: int) -> str:
        credit_data = fetch_credit_data(application_id)

        if not credit_data:
            return "Unable to analyze credit risk – application not found."

        # Defensive validation
        required_fields = [
            "credit_score",
            "annual_income",
            "existing_debts",
            "employment_status",
        ]

        if any(credit_data.get(field) is None for field in required_fields):
            return "Unable to analyze credit risk – incomplete credit data."

        instruction = BASE_PROMPT.format(
            credit_score=credit_data["credit_score"],
            annual_income=credit_data["annual_income"],
            existing_debts=credit_data["existing_debts"],
            employment_status=credit_data["employment_status"],
        )

        agent = LlmAgent(
            model=self.model,
            name="credit_analyzer",
            description="Analyzes credit risk using structured financial rules.",
            instruction=instruction,
            tools=self.tools,
        )

        result = agent.run()

        # Hard safety gate
        if (
            not result
            or "Risk Level" not in result
            or "DTI Ratio" not in result
        ):
            return "Unable to reliably analyze credit risk at this time."

        return result
