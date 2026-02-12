"""Database manager for SQLite operations."""
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any


class DatabaseManager:
    """Manages SQLite database operations for tasks and users."""
    
    def __init__(self, db_path: str = "database/tasks.db"):
        """Initialize database connection and create tables if needed."""
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        """Initialize database schema."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL
            )
        """)
        
        # Create tasks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                start_datetime TEXT NOT NULL,
                end_datetime TEXT NOT NULL,
                assigned_user_id INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (assigned_user_id) REFERENCES users (id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def add_sample_users(self):
        """Add sample users for testing."""
        sample_users = ["Alice", "Bob", "Charlie", "Diana", "Eve"]
        conn = self._get_connection()
        cursor = conn.cursor()
        
        for username in sample_users:
            try:
                cursor.execute(
                    "INSERT INTO users (username) VALUES (?)",
                    (username,)
                )
            except sqlite3.IntegrityError:
                # User already exists
                pass
        
        conn.commit()
        conn.close()
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username (case-insensitive)."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM users WHERE LOWER(username) = LOWER(?)",
            (username,)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_all_users(self) -> List[Dict[str, Any]]:
        """Get all users."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users ORDER BY username")
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def add_user(self, username: str) -> Optional[int]:
        """Add a new user and return their ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO users (username) VALUES (?)",
                (username,)
            )
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def create_task(
        self,
        description: str,
        start_datetime: str,
        end_datetime: str,
        assigned_user_id: int
    ) -> int:
        """Create a new task and return its ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO tasks (description, start_datetime, end_datetime, assigned_user_id)
            VALUES (?, ?, ?, ?)
        """, (description, start_datetime, end_datetime, assigned_user_id))
        
        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return task_id
    
    def get_task_by_id(self, task_id: int) -> Optional[Dict[str, Any]]:
        """Get task by ID with user information."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT t.*, u.username
            FROM tasks t
            JOIN users u ON t.assigned_user_id = u.id
            WHERE t.id = ?
        """, (task_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_all_tasks(self) -> List[Dict[str, Any]]:
        """Get all tasks with user information."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT t.*, u.username
            FROM tasks t
            JOIN users u ON t.assigned_user_id = u.id
            ORDER BY t.start_datetime DESC
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted
