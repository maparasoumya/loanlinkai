#!/bin/bash
# Start the LoanLink AI Backend

cd /Users/algozen/Documents/final/loanlink_ai_extended/backend
/Users/algozen/Documents/final/.venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
