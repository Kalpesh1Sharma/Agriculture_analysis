import sqlite3
import os

def initialize_database():
    db_path = 'database/market_data.db'
    sql_path = 'sql/schema.sql'
    
    # Ensure the database directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    with sqlite3.connect(db_path) as conn:
        with open(sql_path, 'r') as f:
            conn.executescript(f.read())
    print(f"Database initialized at {db_path}")

if __name__ == "__main__":
    initialize_database()