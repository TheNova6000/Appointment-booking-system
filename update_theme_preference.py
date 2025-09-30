
from app import app, db
from models import User
import sqlite3
import os

def update_db():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'appointment.db')
    
    # Check if database file exists
    if not os.path.exists(db_path):
        print(f"Database file not found at {db_path}")
        print("Initializing database...")
        
        # Initialize the database using the Flask app
        with app.app_context():
            db.create_all()
            print("Database created successfully")
    
    # Connect directly to SQLite
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all table names
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print("Available tables:", tables)
    
    # Find the user table (might be named 'user' or 'users')
    user_table = None
    for table in tables:
        if table[0] in ['user', 'users']:
            user_table = table[0]
            break
    
    if not user_table:
        print("No user table found!")
        conn.close()
        return
    
    print(f"Using table: {user_table}")
    
    # Check if column exists
    cursor.execute(f"PRAGMA table_info({user_table})")
    columns = [column[1] for column in cursor.fetchall()]
    print(f"Existing columns: {columns}")
    
    if 'theme_preference' not in columns:
        # Add the theme_preference column to the user table
        cursor.execute(f"ALTER TABLE {user_table} ADD COLUMN theme_preference VARCHAR(20) DEFAULT 'light'")
        conn.commit()
        print("Added theme_preference column to user table")
    else:
        print("theme_preference column already exists")
    
    conn.close()

if __name__ == '__main__':
    update_db()
