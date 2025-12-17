"""Database utilities with MySQL and SQLite support"""
import sqlite3
from typing import Optional, Dict, List
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import get_settings

settings = get_settings()

# Try to import MySQL, but it's optional
try:
    import mysql.connector
    from mysql.connector import Error
    HAS_MYSQL = True
except ImportError:
    HAS_MYSQL = False
    Error = Exception

def get_db_connection():
    """Get database connection based on DB_TYPE"""
    if settings.DB_TYPE == "mysql" and HAS_MYSQL:
        try:
            return mysql.connector.connect(
                host=settings.DB_HOST,
                user=settings.DB_USER,
                password=settings.DB_PASSWORD,
                database=settings.DB_NAME,
                port=settings.DB_PORT,
            )
        except Error as e:
            print(f"MySQL DB Error: {e}")
            # Fall back to SQLite if MySQL fails
            return get_sqlite_connection()
    else:
        return get_sqlite_connection()

def get_sqlite_connection():
    """Get SQLite connection"""
    db_path = Path(__file__).parent.parent / "loanlink_ai.db"
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn

def execute_query(query: str, params: tuple = None) -> Optional[List[Dict]]:
    """Execute SELECT query"""
    conn = get_db_connection()
    if not conn:
        return None
    try:
        if isinstance(conn, sqlite3.Connection):
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            # Convert rows to dictionaries
            columns = [description[0] for description in cursor.description]
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            cursor.close()
            conn.close()
            return results
        else:  # MySQL
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())
            results = cursor.fetchall()
            cursor.close()
            conn.close()
            return results
    except Exception as e:
        print(f"Query Error: {e}")
        return None

def execute_update(query: str, params: tuple = None) -> bool:
    """Execute INSERT/UPDATE/DELETE query"""
    conn = get_db_connection()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"Update Error: {e}")
        return False

def execute_insert_return_id(query: str, params: tuple = None) -> Optional[int]:
    """Execute INSERT query and return the last inserted ID"""
    conn = get_db_connection()
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        
        # Get last insert ID
        if isinstance(conn, sqlite3.Connection):
            last_id = cursor.lastrowid
        else:  # MySQL
            last_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        return last_id
    except Exception as e:
        print(f"Insert Error: {e}")
        return None

def compute_bank_grade(credit_score: int, monthly_income: float) -> str:
    if credit_score >= 750 and monthly_income >= 50000:
        return 'A'
    elif 700 <= credit_score <= 749:
        return 'B'
    elif 650 <= credit_score <= 699:
        return 'C'
    else:
        return 'D'
