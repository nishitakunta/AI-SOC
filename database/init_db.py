# Database Initialization Module

import sqlite3
import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    os.makedirs("database", exist_ok=True)
    
    conn = sqlite3.connect("database/security.db")

    cursor = conn.cursor()


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incidents(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ip TEXT UNIQUE,
        risk_score INTEGER,
        priority TEXT,
        action TEXT,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Create index for faster queries
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_priority ON incidents(priority)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_action ON incidents(action)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_status ON incidents(status)")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS blocked_ips(
        ip TEXT PRIMARY KEY,
        added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

    logger.info("Database initialized successfully")
    print("Database initialized")

except Exception as e:
    logger.error(f"Error initializing database: {str(e)}")
    raise