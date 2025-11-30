#!/usr/bin/env python3
"""
Simple test script to verify Oracle database connection
"""
import os
import sys
from dotenv import load_dotenv
import oracledb

# Load environment variables
load_dotenv()

# Database configuration
DB_CONFIG = {
    "user": os.getenv("ORACLE_USER", ""),
    "password": os.getenv("ORACLE_PASSWORD", ""),
    "dsn": os.getenv("ORACLE_CONNECTION_STRING") or 
          f"{os.getenv('ORACLE_HOST', 'localhost')}:{os.getenv('ORACLE_PORT', '1521')}/{os.getenv('ORACLE_SERVICE_NAME', 'XE')}"
}

def test_connection():
    """Test database connection and basic queries"""
    if not DB_CONFIG["user"] or not DB_CONFIG["password"]:
        print("Error: ORACLE_USER and ORACLE_PASSWORD must be set in .env file")
        return False
    
    try:
        print(f"Connecting to Oracle database as {DB_CONFIG['user']}...")
        conn = oracledb.connect(
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            dsn=DB_CONFIG["dsn"]
        )
        print("✓ Connection successful!")
        
        cursor = conn.cursor()
        
        # Test query: count teachers
        cursor.execute("SELECT COUNT(*) FROM teachers")
        count = cursor.fetchone()[0]
        print(f"✓ Found {count} teacher(s) in database")
        
        # Test query: count students
        cursor.execute("SELECT COUNT(*) FROM students")
        count = cursor.fetchone()[0]
        print(f"✓ Found {count} student(s) in database")
        
        # Test query: count classes
        cursor.execute("SELECT COUNT(*) FROM classes")
        count = cursor.fetchone()[0]
        print(f"✓ Found {count} class(es) in database")
        
        # Test query: get a sample teacher
        cursor.execute("SELECT first_name, last_name FROM teachers WHERE ROWNUM <= 1")
        row = cursor.fetchone()
        if row:
            print(f"✓ Sample teacher: {row[0]} {row[1]}")
        
        cursor.close()
        conn.close()
        
        print("\n✓ All tests passed! Database connection is working correctly.")
        return True
        
    except oracledb.Error as e:
        error, = e.args
        print(f"✗ Database error: {error.message}")
        return False
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)


