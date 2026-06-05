import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = 'database.db'

def init_db():
    print("Initializing SQLite Database...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        email TEXT,
        role TEXT NOT NULL DEFAULT 'user',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create prediction_logs table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS prediction_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        module TEXT NOT NULL,
        inputs TEXT NOT NULL,
        outputs TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create saved_reports table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS saved_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT NOT NULL,
        description TEXT,
        content TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create soil_history table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS soil_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        N INTEGER NOT NULL,
        P INTEGER NOT NULL,
        K INTEGER NOT NULL,
        ph REAL NOT NULL,
        score INTEGER NOT NULL,
        alert_status TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Seed default users if table is empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        print("Seeding default users...")
        admin_pw = generate_password_hash("admin123")
        farmer_pw = generate_password_hash("farmer123")
        
        cursor.execute("INSERT INTO users (username, password_hash, email, role) VALUES (?, ?, ?, ?)",
                       ("admin", admin_pw, "admin@agri-intel.com", "admin"))
        cursor.execute("INSERT INTO users (username, password_hash, email, role) VALUES (?, ?, ?, ?)",
                       ("farmer", farmer_pw, "farmer@agri-intel.com", "user"))
        
        # Add some initial soil history for the farmer to show charts on start
        cursor.execute("SELECT id FROM users WHERE username = 'farmer'")
        farmer_id = cursor.fetchone()[0]
        
        # Historical soil data points
        historical_soil = [
            (farmer_id, 85, 42, 38, 6.2, 75, "Optimal"),
            (farmer_id, 90, 48, 40, 6.4, 82, "Optimal"),
            (farmer_id, 45, 20, 15, 5.5, 40, "N-P-K-Deficient"),
            (farmer_id, 75, 38, 35, 6.0, 70, "Optimal"),
            (farmer_id, 88, 45, 42, 6.5, 88, "Optimal")
        ]
        # Insert historical soil data
        cursor.executemany("INSERT INTO soil_history (user_id, N, P, K, ph, score, alert_status) VALUES (?, ?, ?, ?, ?, ?, ?)", historical_soil)
        
    conn.commit()
    conn.close()
    print("Database initialization complete.")

if __name__ == '__main__':
    init_db()
