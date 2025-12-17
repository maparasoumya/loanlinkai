from datetime import datetime
from typing import Any, Dict

import google.generativeai as genai

try:
    from google.adk.agents import LlmAgent
    from google.adk.core import Runner, Session
    from google.adk.models import GeminiModel
except Exception:
    # Fallback to lightweight shim for local/testing environments.
    from ..adk_fallback import LlmAgent, Runner, Session, GeminiModel

from ..config import get_settings
from .loan_evaluator import LoanEvaluatorAgent
from .credit_analyzer import CreditAnalyzerAgent
from .underwriting_agent import UnderwritingAgent
from .tools import calculate_monthly_payment, get_interest_rate


settings = get_settings()
genai.configure(api_key=settings.GOOGLE_API_KEY)


class MasterLoanAgent:
    """
    Orchestrates loan evaluation across screening, credit analysis,
    underwriting, and explanation stages.
    """

    def __init__(self) -> None:
        self.model = GeminiModel(model_name=settings.GEMINI_MODEL)

        self.loan_evaluator = LoanEvaluatorAgent()
        self.credit_analyzer = CreditAnalyzerAgent()
        self.underwriter = UnderwritingAgent()

        self.explainer = LlmAgent(
            model=self.model,
            name="loan_explainer",
            description="Explains loan decisions clearly to borrowers.",
            instruction=(
                "You are a helpful loan assistant.\n"
                "Explain the final loan decision clearly and politely.\n"
                "Do not provide financial advice.\n"
                "Do not change the decision.\n"
            ),
        )

        self.runner = Runner()

    async def process_message(
        self,
        message: str,
        session: Any,
        application_data: Any = None,
    ) -> Dict[str, Any]:
        """
        Process a user message in a conversational context.

        Args:
            message: User's message
            session: ADK session object
            application_data: Optional application context

        Returns:
            Dict with agent_type, response, and optional metadata
        """
        try:
            assistant_instruction = (
                "You are a helpful personal loan assistant. "
                "Help users understand the loan process, answer questions about their application, "
                "and guide them through next steps. Be friendly and professional."
            )

            assistant_agent = LlmAgent(
                model=self.model,
                name="loan_assistant",
                description="Assists users with loan-related queries and guidance",
                instruction=assistant_instruction,
            )

            response_text = assistant_agent.run()

            return {
                "agent_type": "assistant",
                "response": response_text
                or "How can I help you with your loan application today?",
                "metadata": {
                    "timestamp": datetime.utcnow().isoformat(),
                    "application_id": application_data.get("id")
                    if application_data
                    else None,
                },
            }

        except Exception as exc:
            return {
                "agent_type": "assistant",
                "response": "I encountered an error processing your message. Please try again.",
                "metadata": {
                    "error": str(exc),
                    "timestamp": datetime.utcnow().isoformat(),
                },
            }

    async def evaluate_application(self, application_id: int) -> Dict[str, Any]:
        """
        Runs the full loan evaluation pipeline.
        """
        try:
            eligibility = self.loan_evaluator.evaluate(application_id)

            if eligibility.startswith("INVALID"):
                return {
                    "status": "rejected",
                    "stage": "initial_screening",
                    "result": eligibility,
                    "evaluated_at": datetime.utcnow().isoformat(),
                }

            credit_analysis = self.credit_analyzer.analyze(application_id)
            underwriting_result = self.underwriter.underwrite(application_id)

            decision_text = underwriting_result.lower()
            if "approve" in decision_text:
                status = "approved"
            elif "reject" in decision_text:
                status = "rejected"
            else:
                status = "under_review"

            explanation_session = Session()
            explanation_prompt = (
                "Summarize the following loan decision in simple language:\n\n"
                f"{underwriting_result}"
            )

            explanation = await self.runner.run(
                agent=self.explainer,
                session=explanation_session,
                user_input=explanation_prompt,
            )

            return {
                "status": status,
                "eligibility": eligibility,
                "credit_analysis": credit_analysis,
                "underwriting": underwriting_result,
                "explanation": explanation.text,
                "evaluated_at": datetime.utcnow().isoformat(),
            }

        except Exception as exc:
            return {
                "status": "error",
                "error": str(exc),
                "evaluated_at": datetime.utcnow().isoformat(),
            }
