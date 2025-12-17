# LoanLink AI - Complete Setup Guide

## 🎯 Project Overview

LoanLink AI is a full-stack AI-powered loan processing system with:
- **Frontend**: React/TypeScript with Vite
- **Backend**: FastAPI with Python
- **Database**: MySQL
- **AI Integration**: Google Gemini API

---

## ⚙️ Prerequisites

Before you start, ensure you have:
- **Node.js 16+** and **npm/pnpm** for the frontend
- **Python 3.9+** for the backend
- **MySQL 8.0+** running locally
- **Google API Key** for Gemini AI (optional for demo)

---

## 🔧 Backend Setup

### 1. Configure Environment

```bash
cd backend
cp .env.example .env
```

Edit `.env` with your configuration:
```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=loanlink_db
DB_PORT=3306
GOOGLE_API_KEY=your-api-key-here
DEBUG=False
```

### 2. Install Dependencies

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Initialize Database

```bash
python3 init_db.py
```

This will:
- Create the `loanlink_db` database
- Set up all tables and indexes
- Seed sample data (18 users, 10 loan policies)

### 4. Start Backend Server

```bash
python3 -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Or use the startup script:
```bash
chmod +x run.sh
./run.sh
```

The backend API will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## 🎨 Frontend Setup

### 1. Install Dependencies

```bash
cd frontend
pnpm install
# or npm install
```

### 2. Configure API Connection

The `.env.local` file is already configured:
```env
VITE_API_URL=http://localhost:8000/api
```

### 3. Start Development Server

```bash
pnpm dev
# or npm run dev
```

The frontend will be available at: **http://localhost:5173**

---

## 🗄️ Database Setup

### Automatic Setup (Recommended)

Run the initialization script from the backend:
```bash
cd backend
python3 init_db.py
```

### Manual Setup

If you need to set up manually:

1. **Create Database**:
```sql
mysql -u root -p < backend/database/schema.sql
mysql -u root -p loanlink_db < backend/database/seed_data.sql
```

2. **Verify Setup**:
```sql
mysql -u root -p -e "USE loanlink_db; SHOW TABLES;"
```

---

## 📚 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user

### Loan Applications
- `POST /api/loans/apply` - Create loan application
- `GET /api/loans/{application_id}` - Get application details
- `GET /api/loans` - List all applications
- `POST /api/loans/{application_id}/evaluate` - AI evaluation

### Chat
- `POST /api/chat/message` - Send message to AI
- `GET /api/chat/history/{application_id}` - Get chat history

### Documents
- `POST /api/documents/upload` - Upload documents

### Health
- `GET /health` - Health check
- `GET /` - Root endpoint

Full API documentation available at: **http://localhost:8000/docs**

---

## 🚀 Complete Startup Workflow

### Terminal 1: Start MySQL
```bash
mysql.server start
```

### Terminal 2: Start Backend
```bash
cd backend
source venv/bin/activate  # Or use ./run.sh
python3 -m uvicorn main:app --reload
```

### Terminal 3: Start Frontend
```bash
cd frontend
pnpm dev
```

Now open **http://localhost:5173** in your browser!

---

## 🧪 Testing the Integration

### 1. Register a User
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123",
    "full_name": "Test User"
  }'
```

### 2. Create Loan Application
```bash
curl -X POST "http://localhost:8000/api/loans/apply?user_id=1" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test User",
    "phone_number": "9999999999",
    "address": "123 Main St",
    "loan_amount": 100000,
    "loan_purpose": "Personal",
    "loan_type": "Personal",
    "loan_term_months": 24,
    "annual_income": 720000,
    "employment_status": "Salaried",
    "credit_score": 750
  }'
```

### 3. Send Chat Message
```bash
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "application_id": 1,
    "message": "Hello, how is my application?"
  }'
```

---

## 🛠️ Troubleshooting

### MySQL Connection Error
```
Error: Connection refused on localhost:3306
```
**Solution**: Ensure MySQL is running:
```bash
mysql.server status  # Check status
mysql.server start   # Start if not running
```

### Python Module Not Found
```
ModuleNotFoundError: No module named 'fastapi'
```
**Solution**: Activate virtual environment and reinstall:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Port Already in Use
```
Address already in use: ('0.0.0.0', 8000)
```
**Solution**: Kill the process using the port:
```bash
lsof -i :8000
kill -9 <PID>
```

### CORS Error in Frontend
If you see CORS errors, the backend needs to be running and accessible. Check:
- Backend is running on http://localhost:8000
- Frontend `.env.local` has correct API URL
- Backend CORS middleware is configured

---

## 📁 Project Structure

```
loanlink_ai_extended/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration
│   ├── init_db.py              # Database initialization
│   ├── requirements.txt         # Python dependencies
│   ├── agents/                 # AI agents
│   ├── database/               # SQL files
│   └── utils/                  # Database utilities
├── frontend/
│   ├── src/
│   │   ├── App.tsx             # Main app component
│   │   ├── services/
│   │   │   ├── chatService.ts  # Chat logic
│   │   │   └── apiClient.ts    # API client
│   │   ├── components/         # React components
│   │   ├── pages/              # Page components
│   │   ├── types/              # TypeScript types
│   │   └── hooks/              # React hooks
│   ├── package.json
│   ├── vite.config.ts
│   └── .env.local              # Frontend env config
└── docs/                       # Documentation
```

---

## 🔐 Security Notes

### For Production:
1. **Environment Variables**: Never commit `.env` files
2. **Password Hashing**: Implement bcrypt for password hashing
3. **Authentication**: Add JWT token-based auth
4. **CORS**: Restrict to specific domains
5. **Database**: Use strong passwords, enable SSL
6. **API Keys**: Use secure secret management

---

## 📖 Documentation

- **FastAPI**: https://fastapi.tiangolo.com/
- **React**: https://react.dev/
- **TypeScript**: https://www.typescriptlang.org/
- **Vite**: https://vitejs.dev/
- **MySQL**: https://dev.mysql.com/doc/

---

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review API documentation at `/docs`
3. Check backend logs for errors
4. Check browser console for frontend errors

---

## ✅ Checklist Before Going Live

- [ ] Database initialized with seed data
- [ ] Backend API running and accessible
- [ ] Frontend API client configured correctly
- [ ] Authentication working (register/login)
- [ ] Loan application creation working
- [ ] Chat integration functional
- [ ] Document upload working
- [ ] All CORS issues resolved
- [ ] Error handling implemented
- [ ] Environment variables configured

---

**Happy coding! 🚀**
