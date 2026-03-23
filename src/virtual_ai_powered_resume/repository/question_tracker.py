from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import List, Tuple


class QuestionHistory:
    """
    Tracks the last N questions the user asked.
    """

    def __init__(self, db_file: str = "database/user_questions.db"):
        self.db_path = Path(db_file)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._bootstrap()

    def _bootstrap(self) -> None:
        """Create table on first use."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            conn.commit()

    def add(self, q: str) -> None:
        """Store a single question text."""
        cleaned = q.strip()
        if not cleaned:
            return
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT INTO logs(question) VALUES (?)", (cleaned,))
            conn.commit()

    def top(self, limit: int = 5) -> List[Tuple[str, int]]:
        """Return most frequently asked questions."""
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                """
                SELECT question, COUNT(*) AS freq
                FROM logs
                GROUP BY question
                ORDER BY freq DESC, MAX(created_at) DESC
                LIMIT ?;
                """,
                (limit,),
            )
            return [(row[0], row[1]) for row in cur.fetchall()]
