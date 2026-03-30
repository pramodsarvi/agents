import sqlite3
import time
from typing import Dict, List, Any

class SessionManager:
    """
    SQLite-backed session manager for conversation history.
    Stores persistent chat history for context-aware NLU.
    """
    
    DB_PATH = "chat_history.db"
    _max_turns: int = 10
    
    @classmethod
    def _get_connection(cls):
        """Get SQLite connection"""
        conn = sqlite3.connect(cls.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    @classmethod
    def _init_db(cls):
        """Initialize database table"""
        conn = cls._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp REAL NOT NULL
            )
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_session_id ON chat_history(session_id)")
        conn.commit()
        conn.close()

    @classmethod
    def get_history(cls, session_id: str) -> List[Dict[str, Any]]:
        """Get conversation history for a session from SQLite"""
        cls._init_db() # Ensure DB exists
        conn = cls._get_connection()
        cursor = conn.cursor()
        
        # Get last N * 2 messages (user + ai)
        limit = cls._max_turns * 2
        
        cursor.execute("""
            SELECT role, content, timestamp 
            FROM chat_history 
            WHERE session_id = ? 
            ORDER BY id DESC 
            LIMIT ?
        """, (session_id, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        # Return in chronological order (they were fetched desc)
        return [dict(row) for row in reversed(rows)]
    
    @classmethod
    def add_turn(cls, session_id: str, user_q: str, ai_a: str):
        """Add a conversation turn to SQLite"""
        cls._init_db()
        conn = cls._get_connection()
        cursor = conn.cursor()
        
        now = time.time()
        
        cursor.execute(
            "INSERT INTO chat_history (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
            (session_id, "user", user_q, now)
        )
        
        cursor.execute(
            "INSERT INTO chat_history (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
            (session_id, "assistant", ai_a, now)
        )
        
        conn.commit()
        conn.close()

    @classmethod
    def format_history_for_prompt(cls, session_id: str) -> str:
        """Format history as a string for LLM prompts"""
        history = cls.get_history(session_id)
        if not history:
            return "No previous context."
            
        formatted = []
        for msg in history:
            role = "Human" if msg["role"] == "user" else "AI"
            formatted.append(f"{role}: {msg['content']}")
            
        return "\n".join(formatted)

# Initialize on module load
SessionManager._init_db()
