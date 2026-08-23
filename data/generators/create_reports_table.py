import sqlite3
from pathlib import Path

# Resolve the path exactly as done in the setup script
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "processed" / "erp_database.sqlite"

def create_ai_reports_table():
    """Creates the ai_reports table in the erp_database.sqlite database."""
    print(f"Connecting to database at: {DB_PATH}")
    
    # SQL statement to create the table
    # Using 'IF NOT EXISTS' to prevent errors if run multiple times
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS ai_reports (
        job_id TEXT PRIMARY KEY,
        part_id TEXT NOT NULL,
        status TEXT NOT NULL,
        correlation_id TEXT,
        synthesis_report TEXT,
        error_message TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    try:
        # Connect to the SQLite database and execute the query
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute(create_table_sql)
            conn.commit()
            print("Successfully created 'ai_reports' table (or it already existed).")
            
    except sqlite3.Error as e:
        print(f"An SQLite error occurred: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    create_ai_reports_table()