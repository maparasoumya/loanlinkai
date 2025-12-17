#!/bin/bash
# LoanLink AI - API Testing Script
# This script demonstrates all the main API endpoints

API_URL="http://localhost:8000/api"
USER_ID=1

echo "🚀 LoanLink AI - API Testing Suite"
echo "===================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Health Check
echo -e "${BLUE}1. Testing Health Check...${NC}"
curl -s http://localhost:8000/health | python3 -m json.tool
echo ""

# Test 2: Register User
echo -e "${BLUE}2. Testing User Registration...${NC}"
REGISTER_RESPONSE=$(curl -s -X POST "$API_URL/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "testuser@example.com",
    "username": "testuser",
    "password": "password123",
    "full_name": "Test User"
  }')
echo "$REGISTER_RESPONSE" | python3 -m json.tool
USER_ID=$(echo "$REGISTER_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('user_id', 1))" 2>/dev/null || echo "1")
echo ""

# Test 3: Login User
echo -e "${BLUE}3. Testing User Login...${NC}"
curl -s -X POST "$API_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "testuser@example.com",
    "password": "password123"
  }' | python3 -m json.tool
echo ""

# Test 4: Create Loan Application
echo -e "${BLUE}4. Creating Loan Application...${NC}"
LOAN_RESPONSE=$(curl -s -X POST "$API_URL/loans/apply?user_id=$USER_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test User",
    "phone_number": "9999999999",
    "address": "123 Main Street, City",
    "loan_amount": 100000,
    "loan_purpose": "Personal Expenses",
    "loan_type": "Personal",
    "loan_term_months": 24,
    "annual_income": 720000,
    "employment_status": "Salaried",
    "employer_name": "Tech Company",
    "credit_score": 750,
    "existing_debts": 50000
  }')
echo "$LOAN_RESPONSE" | python3 -m json.tool
APPLICATION_ID=$(echo "$LOAN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('application_id', 1))" 2>/dev/null || echo "1")
echo ""

# Test 5: Get Loan Application
echo -e "${BLUE}5. Getting Loan Application Details...${NC}"
curl -s -X GET "$API_URL/loans/$APPLICATION_ID" \
  -H "Content-Type: application/json" | python3 -m json.tool
echo ""

# Test 6: List Loan Applications
echo -e "${BLUE}6. Listing All Loan Applications...${NC}"
curl -s -X GET "$API_URL/loans?user_id=$USER_ID" \
  -H "Content-Type: application/json" | python3 -m json.tool
echo ""

# Test 7: Send Chat Message
echo -e "${BLUE}7. Sending Chat Message...${NC}"
curl -s -X POST "$API_URL/chat/message" \
  -H "Content-Type: application/json" \
  -d '{
    "application_id": '$APPLICATION_ID',
    "message": "Hello, how is my loan application progressing?"
  }' | python3 -m json.tool
echo ""

# Test 8: Get Chat History
echo -e "${BLUE}8. Getting Chat History...${NC}"
curl -s -X GET "$API_URL/chat/history/$APPLICATION_ID" \
  -H "Content-Type: application/json" | python3 -m json.tool
echo ""

# Test 9: Evaluate Loan Application
echo -e "${BLUE}9. Evaluating Loan Application...${NC}"
curl -s -X POST "$API_URL/loans/$APPLICATION_ID/evaluate" \
  -H "Content-Type: application/json" | python3 -m json.tool
echo ""

echo -e "${GREEN}✅ All API tests completed!${NC}"
echo ""
echo -e "${YELLOW}💡 Notes:${NC}"
echo "  - API Documentation: http://localhost:8000/docs"
echo "  - Backend running on: http://localhost:8000"
echo "  - Database type: SQLite (development)"
echo "  - All responses are JSON formatted"
echo ""
