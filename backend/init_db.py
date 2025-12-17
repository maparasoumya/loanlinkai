#!/usr/bin/env python3
"""
Database initialization script for LoanLink AI
Run this to set up the database schema and seed data
Supports both MySQL and SQLite
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from config import get_settings

settings = get_settings()

# Try MySQL first, fall back to SQLite if not available
try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
    HAS_MYSQL = True
except ImportError:
    HAS_MYSQL = False


def read_sql_file(filename):
    """Read SQL file"""
    sql_path = Path(__file__).parent / "database" / filename
    if not sql_path.exists():
        print(f"❌ File not found: {sql_path}")
        return ""
    with open(sql_path, "r") as f:
        return f.read()


def initialize_mysql():
    """Initialize MySQL database"""
    try:
        print("🔗 Connecting to MySQL...")
        conn = mysql.connector.connect(
            host=settings.DB_HOST,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            port=settings.DB_PORT,
        )
        cursor = conn.cursor()
        print("✅ Connected to MySQL")

        # Create database
        print(f"📦 Creating database '{settings.DB_NAME}'...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {settings.DB_NAME};")
        cursor.execute(f"USE {settings.DB_NAME};")
        print(f"✅ Database '{settings.DB_NAME}' ready")

        # Execute schema
        print("📋 Executing schema...")
        schema_sql = read_sql_file("schema.sql")
        for statement in schema_sql.split(";"):
            statement = statement.strip()
            if statement:
                try:
                    cursor.execute(statement)
                except MySQLError as e:
                    # Table might already exist, that's okay
                    if "already exists" not in str(e):
                        print(f"⚠️  Schema error: {e}")
        conn.commit()
        print("✅ Schema created successfully")

        # Execute seed data
        print("🌱 Seeding data...")
        seed_sql = read_sql_file("seed_data.sql")
        if seed_sql:
            for statement in seed_sql.split(";"):
                statement = statement.strip()
                if statement:
                    try:
                        cursor.execute(statement)
                    except MySQLError as e:
                        # Ignore duplicate entry errors for seed data
                        if "duplicate" not in str(e).lower():
                            print(f"⚠️  Seed data warning: {e}")
            conn.commit()
            print("✅ Data seeded successfully")
        else:
            print("⚠️  No seed data found, skipping...")

        cursor.close()
        conn.close()

        print("\n" + "=" * 50)
        print("🎉 MySQL Database initialization completed!")
        print("=" * 50)
        print(f"Database: {settings.DB_NAME}")
        print(f"Host: {settings.DB_HOST}")
        print(f"Port: {settings.DB_PORT}")

        return True

    except Exception as e:
        print(f"❌ MySQL initialization error: {e}")
        return False


def initialize_sqlite():
    """Initialize SQLite database (fallback)"""
    try:
        import sqlite3
        
        db_path = Path(__file__).parent / "loanlink_ai.db"
        print(f"📱 Using SQLite database at: {db_path}")
        
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        print("📋 Creating tables...")
        
        # Create tables for SQLite (simplified schema)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT,
                is_active BOOLEAN DEFAULT 1,
                is_verified BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS loan_applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                full_name TEXT NOT NULL,
                phone_number TEXT,
                address TEXT,
                loan_amount REAL NOT NULL,
                loan_purpose TEXT NOT NULL,
                loan_type TEXT DEFAULT 'Personal',
                loan_term_months INTEGER NOT NULL,
                annual_income REAL NOT NULL,
                employment_status TEXT NOT NULL,
                employer_name TEXT,
                credit_score INTEGER,
                existing_debts REAL DEFAULT 0,
                status TEXT DEFAULT 'pending',
                ai_recommendation TEXT,
                risk_assessment TEXT,
                interest_rate REAL,
                monthly_payment REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_id TEXT UNIQUE NOT NULL,
                session_state TEXT,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                application_id INTEGER,
                role TEXT NOT NULL,
                agent_type TEXT,
                content TEXT NOT NULL,
                interaction_metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES agent_sessions(id),
                FOREIGN KEY (application_id) REFERENCES loan_applications(id)
            )
        """)
        
        # Seed sample users
        sample_users = [
            ('raj.kumar@email.com', 'raj_kumar', 'hashed_pass', 'Raj Kumar'),
            ('priya.sharma@email.com', 'priya_sharma', 'hashed_pass', 'Priya Sharma'),
            ('amit.patel@email.com', 'amit_patel', 'hashed_pass', 'Amit Patel'),
            ('neha.singh@email.com', 'neha_singh', 'hashed_pass', 'Neha Singh'),
        ]
        
        print("🌱 Seeding sample data...")
        for email, username, password, full_name in sample_users:
            try:
                cursor.execute(
                    "INSERT INTO users (email, username, password, full_name) VALUES (?, ?, ?, ?)",
                    (email, username, password, full_name)
                )
            except sqlite3.IntegrityError:
                pass  # User already exists
        
        conn.commit()
        print("✅ SQLite tables created successfully")
        
        print("\n" + "=" * 50)
        print("🎉 SQLite Database initialization completed!")
        print("=" * 50)
        print(f"Database: {db_path}")
        print("\nNote: Using SQLite for demo purposes.")
        print("For production, use MySQL/PostgreSQL instead.")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ SQLite initialization error: {e}")
        return False


def initialize_database():
    """Main initialization function"""
    print("🚀 LoanLink AI Database Initialization")
    print("=" * 50)
    print()
    
    if HAS_MYSQL:
        print("Attempting MySQL connection...")
        if initialize_mysql():
            return True
        else:
            print("\n⚠️  MySQL initialization failed, falling back to SQLite...")
    else:
        print("MySQL not available, using SQLite...")
    
    # Fall back to SQLite
    return initialize_sqlite()


if __name__ == "__main__":
    success = initialize_database()
    if not success:
        print("\n❌ Database initialization failed!")
        sys.exit(1)
    else:
        print("\nYou can now start the backend with:")
        print("  python -m uvicorn main:app --reload")
