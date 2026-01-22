import sqlite3
from datetime import datetime
import json
from typing import List, Dict, Any

class Database:
    def __init__(self, db_path="data/database.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                face_encoding BLOB,
                registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP,
                total_visits INTEGER DEFAULT 0
            )
        ''')
        
        # Create attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                check_in TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                check_out TIMESTAMP,
                duration INTEGER,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Create logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                event_type TEXT,
                description TEXT,
                user_id INTEGER,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, name: str, face_encoding: bytes = None) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO users (name, face_encoding) VALUES (?, ?)",
            (name, face_encoding)
        )
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return user_id
    
    def record_attendance(self, user_id: int):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if there's an open attendance record
        cursor.execute('''
            SELECT id FROM attendance 
            WHERE user_id = ? AND check_out IS NULL
            ORDER BY check_in DESC LIMIT 1
        ''', (user_id,))
        
        result = cursor.fetchone()
        
        if result is None:
            # Create new attendance record
            cursor.execute('''
                INSERT INTO attendance (user_id) VALUES (?)
            ''', (user_id,))
            
            # Update user's last_seen and total_visits
            cursor.execute('''
                UPDATE users 
                SET last_seen = CURRENT_TIMESTAMP, 
                    total_visits = total_visits + 1 
                WHERE id = ?
            ''', (user_id,))
        
        conn.commit()
        conn.close()
    
    def get_daily_stats(self, date: datetime = None) -> Dict[str, Any]:
        if date is None:
            date = datetime.now().date()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get daily attendance count
        cursor.execute('''
            SELECT COUNT(DISTINCT user_id) 
            FROM attendance 
            WHERE DATE(check_in) = ?
        ''', (date.strftime('%Y-%m-%d'),))
        
        daily_count = cursor.fetchone()[0] or 0
        
        # Get total users
        cursor.execute('SELECT COUNT(*) FROM users')
        total_users = cursor.fetchone()[0] or 0
        
        # Get recent activity
        cursor.execute('''
            SELECT u.name, a.check_in 
            FROM attendance a
            JOIN users u ON a.user_id = u.id
            WHERE DATE(a.check_in) = ?
            ORDER BY a.check_in DESC
            LIMIT 10
        ''', (date.strftime('%Y-%m-%d'),))
        
        recent_activity = cursor.fetchall()
        
        conn.close()
        
        return {
            'daily_count': daily_count,
            'total_users': total_users,
            'recent_activity': recent_activity
        }