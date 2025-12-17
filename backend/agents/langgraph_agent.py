from typing import Dict, Any
from services.gemini_client import generate_structured_evaluation


class LangGraphAgent:
    """Lightweight orchestrator that uses the Gemini client to evaluate loan applications.
    This is a scaffold: replace with a proper LangGraph/CrewAI orchestration when available.
    """

    def __init__(self):
        pass

    async def evaluate_application(self, application: Dict[str, Any]) -> Dict[str, Any]:
        # Build a prompt describing the application
        prompt = (
            f"Evaluate loan application {application.get('id')} for {application.get('full_name')}. "
            f"Loan amount: {application.get('loan_amount')}, income: {application.get('annual_income')}. "
            "Return a JSON object with fields: status, interest_rate, monthly_payment, credit_analysis, underwriting, explanation."
        )

        evaluation = generate_structured_evaluation(prompt)
        # Ensure returned shape
        return evaluation
