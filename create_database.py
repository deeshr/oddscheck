"""
Quick script to create the oddscheck database if it doesn't exist.
Run this before running main.py for the first time.
"""

import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def create_database():
    """Create the oddscheck database if it doesn't exist."""

    # Connect to PostgreSQL server (default postgres database)
    try:
        conn = psycopg2.connect(
            dbname='postgres',
            user='postgres',
            password='deesh2004',
            host='localhost',
            port='5432'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'oddscheck'")
        exists = cursor.fetchone()

        if exists:
            print("[OK] Database 'oddscheck' already exists")
        else:
            # Create database
            cursor.execute(sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier('oddscheck')
            ))
            print("[SUCCESS] Database 'oddscheck' created successfully")

        cursor.close()
        conn.close()

        print("\nYou can now run: python main.py")

    except psycopg2.Error as e:
        print(f"[ERROR] Database creation failed: {e}")
        print("\nAlternative: Open pgAdmin and run:")
        print("CREATE DATABASE oddscheck;")
        return False

    return True

if __name__ == "__main__":
    print("Creating oddscheck database...")
    print("-" * 50)
    create_database()
