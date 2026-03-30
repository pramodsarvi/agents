"""
Authentication and persistent chat session ownership.
"""

from __future__ import annotations

import os
import sqlite3
import time
import uuid
from typing import Any, Dict, List, Optional

import bcrypt
import jwt


class AuthError(Exception):
    pass


class AuthManager:
    DB_PATH = "app_auth.db"

    def __init__(self) -> None:
        self.jwt_secret = os.getenv("APP_JWT_SECRET", "change-this-secret-in-production")
        self.jwt_algorithm = "HS256"
        self.token_ttl_seconds = int(os.getenv("APP_JWT_TTL_SECONDS", "604800"))
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_sessions (
                session_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            """
        )
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_chat_sessions_user_id ON chat_sessions(user_id)")
        conn.commit()
        conn.close()

    def create_user(self, username: str, password: str) -> Dict[str, Any]:
        username = username.strip().lower()
        if len(username) < 3:
            raise AuthError("Username must be at least 3 characters long")
        if len(password) < 8:
            raise AuthError("Password must be at least 8 characters long")

        password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        now = time.time()
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                (username, password_hash, now),
            )
            conn.commit()
            user_id = cursor.lastrowid
        except sqlite3.IntegrityError as exc:
            raise AuthError("Username already exists") from exc
        finally:
            conn.close()

        return {"id": user_id, "username": username}

    def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        username = username.strip().lower()
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()

        if not row or not bcrypt.checkpw(password.encode("utf-8"), row["password_hash"].encode("utf-8")):
            raise AuthError("Invalid username or password")

        return {"id": row["id"], "username": row["username"]}

    def create_token(self, user: Dict[str, Any]) -> str:
        now = int(time.time())
        payload = {
            "sub": str(user["id"]),
            "username": user["username"],
            "iat": now,
            "exp": now + self.token_ttl_seconds,
        }
        return jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)

    def verify_token(self, token: str) -> Dict[str, Any]:
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=[self.jwt_algorithm])
        except jwt.PyJWTError as exc:
            raise AuthError("Invalid or expired token") from exc

        user_id = int(payload["sub"])
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, username FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            raise AuthError("User not found")
        return {"id": row["id"], "username": row["username"]}

    def list_sessions(self, user_id: int) -> List[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT session_id, title, created_at, updated_at
            FROM chat_sessions
            WHERE user_id = ?
            ORDER BY updated_at DESC
            """,
            (user_id,),
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def create_session(self, user_id: int, title: str = "New chat") -> Dict[str, Any]:
        session_id = f"chat-{uuid.uuid4().hex}"
        now = time.time()
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO chat_sessions (session_id, user_id, title, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_id, user_id, title, now, now),
        )
        conn.commit()
        conn.close()
        return {
            "session_id": session_id,
            "title": title,
            "created_at": now,
            "updated_at": now,
        }

    def ensure_session_access(self, user_id: int, session_id: str) -> Dict[str, Any]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT session_id, user_id, title, created_at, updated_at FROM chat_sessions WHERE session_id = ?",
            (session_id,),
        )
        row = cursor.fetchone()
        conn.close()
        if not row:
            raise AuthError("Session not found")
        if row["user_id"] != user_id:
            raise AuthError("You do not have access to this session")
        return dict(row)

    def update_session_title(self, user_id: int, session_id: str, question: str) -> None:
        question = " ".join(question.split()).strip()
        title = (question[:57] + "...") if len(question) > 60 else question
        if not title:
            return

        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE chat_sessions
            SET title = CASE WHEN title = 'New chat' THEN ? ELSE title END,
                updated_at = ?
            WHERE session_id = ? AND user_id = ?
            """,
            (title, time.time(), session_id, user_id),
        )
        conn.commit()
        conn.close()


auth_manager = AuthManager()
