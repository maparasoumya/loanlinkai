"""
LoanLink AI Backend - FastAPI Application
Main entry point for the loan processing system
"""

import json
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr

from config import get_settings
from utils.db_utils import get_db_connection, execute_query, execute_update, execute_insert_return_id
from agents.tools import (
    calculate_monthly_payment,
    get_interest_rate,
    calculate_dti_ratio,
    assess_creditworthiness,
)
from agents.langgraph_agent import LangGraphAgent
from services.pdf_generator import create_sanction_pdf

# Configuration
settings = get_settings()

# Initialize agents lazily to avoid import errors
master_agent = None

def get_master_agent():
    """Lazy load master agent"""
    global master_agent
    if master_agent is None:
        try:
            from agents.master_agent import MasterLoanAgent
            master_agent = MasterLoanAgent()
        except Exception as e:
            print(f"⚠️  Warning: Could not initialize master agent: {e}")
    return master_agent

# ==================== Models ====================


class UserRegisterRequest(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: str


class UserLoginRequest(BaseModel):
    email: str
    password: str


class LoanApplicationRequest(BaseModel):
    full_name: str
    phone_number: str
    address: str
    loan_amount: float
    loan_purpose: str
    loan_type: str  # Personal, Home, Education, Business
    loan_term_months: int
    annual_income: float
    employment_status: str
    employer_name: Optional[str] = None
    credit_score: Optional[int] = None
    existing_debts: float = 0.0


class ChatMessageRequest(BaseModel):
    application_id: int
    message: str


class DocumentUploadRequest(BaseModel):
    application_id: int
    document_type: str  # e.g., "proof_of_income", "id_proof", etc.


# ==================== Lifecycle ====================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events"""
    # Startup
    print("🚀 LoanLink AI Backend Starting...")
    initialize_database()
    print("✅ Database initialized")

    yield

    # Shutdown
    print("🛑 LoanLink AI Backend Shutting Down...")


# ==================== FastAPI App ====================

app = FastAPI(
    title="LoanLink AI Backend",
    description="AI-powered loan processing system",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    # Allow local Vite dev server origins (adjust if you run on other ports/hosts)
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Database Initialization ====================


def initialize_database():
    """Initialize database schema on startup"""
    try:
        if settings.DB_TYPE == "mysql":
            # MySQL initialization (if available)
            try:
                import mysql.connector
                conn = mysql.connector.connect(
                    host=settings.DB_HOST,
                    user=settings.DB_USER,
                    password=settings.DB_PASSWORD,
                    port=settings.DB_PORT,
                )
                cursor = conn.cursor()
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {settings.DB_NAME}")
                cursor.execute(f"USE {settings.DB_NAME}")
                conn.commit()
                cursor.close()
                conn.close()
                print("✅ MySQL database initialized")
            except Exception as e:
                print(f"⚠️  MySQL initialization skipped: {e}")
        else:
            # SQLite is automatically initialized
            print("✅ SQLite database ready")

    except Exception as e:
        print(f"❌ Database initialization error: {e}")


# ==================== Auth Endpoints ====================


@app.post("/api/auth/register")
async def register(request: UserRegisterRequest):
    """Register a new user"""
    try:
        # Check if user already exists
        result = execute_query(
            "SELECT id FROM users WHERE email = ? OR username = ?",
            (request.email, request.username),
        )
        if result:
            raise HTTPException(status_code=409, detail="User already exists")

        # Insert new user
        query = """
            INSERT INTO users (email, username, password, full_name)
            VALUES (?, ?, ?, ?)
        """
        user_id = execute_insert_return_id(
            query,
            (request.email, request.username, request.password, request.full_name)
        )

        if not user_id:
            raise Exception("Failed to create user")

        return {
            "success": True,
            "user_id": user_id,
            "email": request.email,
            "message": "User registered successfully",
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/auth/login")
async def login(request: UserLoginRequest):
    """Login user"""
    try:
        result = execute_query(
            "SELECT id, email, username, full_name FROM users WHERE email = %s AND password = %s",
            (request.email, request.password),
        )

        if not result:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        user = result[0]
        return {
            "success": True,
            "user_id": user["id"],
            "email": user["email"],
            "username": user["username"],
            "full_name": user["full_name"],
            "message": "Login successful",
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Loan Application Endpoints ====================


@app.post("/api/loans/apply")
async def create_loan_application(request: LoanApplicationRequest, user_id: int):
    """Create a new loan application"""
    try:
        # Calculate financial metrics
        monthly_income = request.annual_income / 12
        new_monthly_debt = request.existing_debts / 12
        total_monthly_debt = new_monthly_debt + calculate_monthly_payment(
            request.loan_amount, 7.5, request.loan_term_months
        )
        dti_ratio = calculate_dti_ratio(total_monthly_debt, monthly_income)
        interest_rate = get_interest_rate(
            request.credit_score or 650, request.loan_amount, request.loan_term_months
        )
        monthly_payment = calculate_monthly_payment(
            request.loan_amount, interest_rate, request.loan_term_months
        )

        # Assess creditworthiness
        credit_assessment = assess_creditworthiness(
            request.credit_score or 650,
            request.annual_income,
            request.existing_debts,
            request.employment_status,
        )

        query = """
            INSERT INTO loan_applications (
                user_id, full_name, phone_number, address,
                loan_amount, loan_purpose, loan_type, loan_term_months,
                annual_income, employment_status, employer_name,
                credit_score, existing_debts, interest_rate, monthly_payment,
                risk_assessment, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params = (
            user_id,
            request.full_name,
            request.phone_number,
            request.address,
            request.loan_amount,
            request.loan_purpose,
            request.loan_type,
            request.loan_term_months,
            request.annual_income,
            request.employment_status,
            request.employer_name,
            request.credit_score or 650,
            request.existing_debts,
            interest_rate,
            monthly_payment,
            json.dumps(credit_assessment),
            "pending",
        )
        
        application_id = execute_insert_return_id(query, params)
        
        if not application_id:
            raise Exception("Failed to create application")

        return {
            "success": True,
            "application_id": application_id,
            "interest_rate": interest_rate,
            "monthly_payment": monthly_payment,
            "dti_ratio": dti_ratio,
            "credit_assessment": credit_assessment,
            "message": "Loan application created successfully",
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/loans/{application_id}")
async def get_loan_application(application_id: int):
    """Get loan application details"""
    try:
        result = execute_query(
            """
            SELECT id, user_id, full_name, phone_number, address,
                   loan_amount, loan_purpose, loan_type, loan_term_months,
                   annual_income, employment_status, employer_name,
                   credit_score, existing_debts, interest_rate, monthly_payment,
                   risk_assessment, status, created_at, processed_at
            FROM loan_applications
            WHERE id = %s
            """,
            (application_id,),
        )

        if not result:
            raise HTTPException(status_code=404, detail="Application not found")

        app_data = result[0]
        if app_data["risk_assessment"]:
            app_data["risk_assessment"] = json.loads(app_data["risk_assessment"])

        return {"success": True, "data": app_data}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/demo/profile")
async def demo_profile():
    """Return a demo customer profile for frontend integration testing.
    This attempts to read the first user and any loan application for that user
    and returns a small profile object usable by the frontend.
    """
    try:
        # Get first user
        result = execute_query("SELECT id, email, full_name FROM users LIMIT 1")
        if not result:
            # Fallback demo profile
            profile = {
                "id": "demo_1",
                "name": "Demo User",
                "phone": "+1 000 000 0000",
                "email": "demo@example.com",
                "address": "Demo Address",
                "creditScore": 700,
                "preApprovedLimit": 100000,
                "kycVerified": False,
            }
            return {"success": True, "data": profile}

        user = result[0]

        # Try to fetch one loan application to populate phone/address/limit if available
        loan = execute_query(
            "SELECT id, phone_number, address, loan_amount FROM loan_applications WHERE user_id = ? LIMIT 1",
            (user["id"],),
        )

        profile = {
            "id": user["id"],
            "name": user.get("full_name") or user.get("email"),
            "phone": loan[0]["phone_number"] if loan else "",
            "email": user.get("email"),
            "address": loan[0]["address"] if loan else "",
            "creditScore": None,
            "preApprovedLimit": loan[0]["loan_amount"] if loan else None,
            "kycVerified": False,
        }

        return {"success": True, "data": profile}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/loans/{application_id}/evaluate")
async def evaluate_loan_application(application_id: int):
    """Evaluate loan application using AI agents"""
    try:
        result = execute_query(
            """
            SELECT id, user_id, loan_amount, annual_income, employment_status,
                   loan_term_months, credit_score, existing_debts, interest_rate
            FROM loan_applications
            WHERE id = ?
            """,
            (application_id,),
        )

        if not result:
            raise HTTPException(status_code=404, detail="Application not found")

        agent = get_master_agent()
        if agent is None:
            # Return mock evaluation if agent is not available
            evaluation = {
                "status": "approved",
                "eligibility": "Eligible for loan",
                "credit_analysis": "Good creditworthiness",
                "underwriting": "Approved",
                "explanation": "Your loan application has been evaluated and approved based on your financial profile.",
                "evaluated_at": datetime.utcnow().isoformat(),
            }
        else:
            evaluation = await agent.evaluate_application(application_id)

        # Update application with evaluation results
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE loan_applications
            SET status = ?, ai_recommendation = ?
            WHERE id = ?
            """,
            (
                evaluation.get("status", "under_review"),
                json.dumps(evaluation),
                application_id,
            ),
        )
        conn.commit()
        cursor.close()
        conn.close()

        return {"success": True, "evaluation": evaluation}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/loans")
async def list_loan_applications(user_id: int):
    """List all loan applications for a user"""
    try:
        result = execute_query(
            """
            SELECT id, loan_amount, loan_type, status, created_at, monthly_payment
            FROM loan_applications
            WHERE user_id = %s
            ORDER BY created_at DESC
            """,
            (user_id,),
        )

        return {"success": True, "data": result or []}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Chat Endpoints ====================


@app.post("/api/chat/message")
async def send_chat_message(request: ChatMessageRequest):
    """Send a message to the AI assistant"""
    try:
        # Create or get agent session
        conn = get_db_connection()
        cursor = conn.cursor()

        session_id = str(uuid.uuid4())
        cursor.execute(
            """
            INSERT INTO agent_sessions (user_id, session_id, session_state, is_active)
            SELECT user_id, %s, %s, TRUE FROM loan_applications WHERE id = %s
            """,
            (session_id, json.dumps({"application_id": request.application_id}), request.application_id),
        )
        conn.commit()

        # Get agent response
        response = await master_agent.process_message(
            request.message,
            session=None,
            application_data={"id": request.application_id},
        )

        # Store interaction
        cursor.execute(
            """
            INSERT INTO agent_interactions (session_id, application_id, role, agent_type, content, interaction_metadata)
            SELECT id, %s, 'assistant', %s, %s, %s
            FROM agent_sessions WHERE session_id = %s
            """,
            (
                request.application_id,
                response.get("agent_type", "assistant"),
                response.get("response", ""),
                json.dumps(response.get("metadata", {})),
                session_id,
            ),
        )
        conn.commit()
        cursor.close()
        conn.close()

        return {
            "success": True,
            "session_id": session_id,
            "response": response.get("response"),
            "metadata": response.get("metadata"),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chat/history/{application_id}")
async def get_chat_history(application_id: int):
    """Get chat history for a loan application"""
    try:
        result = execute_query(
            """
            SELECT ai.id, ai.role, ai.content, ai.created_at, ai.agent_type
            FROM agent_interactions ai
            JOIN agent_sessions s ON ai.session_id = s.id
            WHERE ai.application_id = %s
            ORDER BY ai.created_at ASC
            """,
            (application_id,),
        )

        return {"success": True, "messages": result or []}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== LangGraph / Gemini Evaluation Endpoint ====================

@app.post("/api/generate-eval/{application_id}")
async def generate_evaluation(application_id: int):
    """Run the LangGraphAgent (Gemini wrapper) to evaluate a loan application and persist results."""
    try:
        result = execute_query(
            "SELECT * FROM loan_applications WHERE id = ?",
            (application_id,),
        )
        if not result:
            raise HTTPException(status_code=404, detail="Application not found")

        application = result[0]

        agent = LangGraphAgent()
        evaluation = await agent.evaluate_application(application)

        # Persist evaluation summary
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE loan_applications
            SET status = ?, ai_recommendation = ?, interest_rate = ?, monthly_payment = ?
            WHERE id = ?
            """,
            (
                evaluation.get("status", "under_review"),
                json.dumps(evaluation),
                evaluation.get("interest_rate"),
                evaluation.get("monthly_payment"),
                application_id,
            ),
        )
        conn.commit()
        cursor.close()
        conn.close()

        return {"success": True, "evaluation": evaluation}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== PDF Sanction Letter Endpoint ====================

from fastapi.responses import StreamingResponse
import io

@app.get("/api/pdf/sanction/{application_id}")
async def get_sanction_pdf(application_id: int):
    try:
        result = execute_query(
            "SELECT * FROM loan_applications WHERE id = ?",
            (application_id,),
        )
        if not result:
            raise HTTPException(status_code=404, detail="Application not found")

        app_data = result[0]
        # Try to parse existing ai_recommendation if it's JSON
        try:
            if app_data.get("ai_recommendation"):
                app_data["ai_recommendation"] = json.loads(app_data["ai_recommendation"])
        except Exception:
            pass

        pdf_bytes = create_sanction_pdf(app_data)
        return StreamingResponse(io.BytesIO(pdf_bytes), media_type="application/pdf", headers={
            "Content-Disposition": f'attachment; filename="sanction_{application_id}.pdf"'
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Document Upload Endpoints ====================


@app.post("/api/documents/upload")
async def upload_document(
    application_id: int = Form(...),
    document_type: str = Form(...),
    file: UploadFile = File(...),
):
    """Upload document for loan application"""
    try:
        # In a real app, save to S3 or similar
        file_content = await file.read()

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE loan_applications
            SET status = 'documents_pending'
            WHERE id = %s
            """,
            (application_id,),
        )
        conn.commit()
        cursor.close()
        conn.close()

        return {
            "success": True,
            "application_id": application_id,
            "document_type": document_type,
            "filename": file.filename,
            "message": "Document uploaded successfully",
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Health Check ====================


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "debug": settings.DEBUG,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to LoanLink AI Backend",
        "version": "1.0.0",
        "docs": "/docs",
    }


# ==================== Error Handlers ====================


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return {
        "success": False,
        "error": exc.detail,
        "status_code": exc.status_code,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
