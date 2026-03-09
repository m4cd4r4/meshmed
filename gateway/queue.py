"""
SQLite-backed persistent delivery queue.
Pending submissions survive a Pi reboot or power cut.
"""
import logging
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

log = logging.getLogger("meshmed.queue")

MAX_ATTEMPTS = 10


@dataclass
class QueueItem:
    id: int
    payload: bytes
    attempts: int
    enqueued_at: float


class DeliveryQueue:
    def __init__(self, db_path: str):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_db()

    def _init_db(self):
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payload BLOB NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                enqueued_at REAL NOT NULL,
                delivered INTEGER NOT NULL DEFAULT 0
            )
        """)
        self._conn.commit()

    def enqueue(self, payload: bytes) -> int:
        cur = self._conn.execute(
            "INSERT INTO queue (payload, enqueued_at) VALUES (?, ?)",
            (payload, time.time()),
        )
        self._conn.commit()
        log.info("Queued submission id=%d (%d bytes)", cur.lastrowid, len(payload))
        return cur.lastrowid

    def get_pending(self, limit: int = 10) -> List[QueueItem]:
        rows = self._conn.execute(
            """
            SELECT id, payload, attempts, enqueued_at
            FROM queue
            WHERE delivered = 0 AND attempts < ?
            ORDER BY enqueued_at ASC
            LIMIT ?
            """,
            (MAX_ATTEMPTS, limit),
        ).fetchall()
        return [QueueItem(id=r[0], payload=r[1], attempts=r[2], enqueued_at=r[3]) for r in rows]

    def mark_delivered(self, item_id: int):
        self._conn.execute(
            "UPDATE queue SET delivered = 1 WHERE id = ?", (item_id,)
        )
        self._conn.commit()

    def increment_attempts(self, item_id: int):
        self._conn.execute(
            "UPDATE queue SET attempts = attempts + 1 WHERE id = ?", (item_id,)
        )
        self._conn.commit()
