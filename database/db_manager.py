"""
SQLite database manager for the Drowsiness Detection System.
Handles sessions, logged events (blinks/yawns/alerts), and score history.
"""
import sqlite3
import os
import threading
from datetime import datetime

import config


class DBManager:
    def __init__(self, db_path=config.DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with self._lock, self._connect() as conn:
            with open(schema_path, "r") as f:
                conn.executescript(f.read())
            conn.commit()

    # ---------------- Sessions ----------------
    def create_session(self, driver_name="Unknown"):
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO sessions (driver_name, start_time, final_score) VALUES (?, ?, ?)",
                (driver_name, datetime.now().isoformat(), config.SCORE_START),
            )
            conn.commit()
            return cur.lastrowid

    def end_session(self, session_id, final_score, totals):
        with self._lock, self._connect() as conn:
            conn.execute(
                """UPDATE sessions
                   SET end_time = ?, final_score = ?, total_blinks = ?,
                       total_yawns = ?, total_drowsy_alerts = ?, total_distraction_alerts = ?
                   WHERE id = ?""",
                (
                    datetime.now().isoformat(),
                    final_score,
                    totals.get("blinks", 0),
                    totals.get("yawns", 0),
                    totals.get("drowsy_alerts", 0),
                    totals.get("distraction_alerts", 0),
                    session_id,
                ),
            )
            conn.commit()

    def get_sessions(self, limit=50):
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sessions ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_session(self, session_id):
        with self._lock, self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
            return dict(row) if row else None

    # ---------------- Events ----------------
    def log_event(self, session_id, event_type, ear=None, mar=None, score=None):
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO events (session_id, event_type, timestamp, ear_value, mar_value, score_at_event)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (session_id, event_type, datetime.now().isoformat(), ear, mar, score),
            )
            conn.commit()

    def get_events(self, session_id, limit=200):
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM events WHERE session_id = ? ORDER BY id DESC LIMIT ?",
                (session_id, limit),
            ).fetchall()
            return [dict(r) for r in rows]

    # ---------------- Score log ----------------
    def log_score(self, session_id, score):
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT INTO score_log (session_id, timestamp, score) VALUES (?, ?, ?)",
                (session_id, datetime.now().isoformat(), score),
            )
            conn.commit()

    def get_score_history(self, session_id, limit=500):
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM score_log WHERE session_id = ? ORDER BY id ASC LIMIT ?",
                (session_id, limit),
            ).fetchall()
            return [dict(r) for r in rows]

    # ---------------- Stats ----------------
    def get_summary_stats(self):
        with self._lock, self._connect() as conn:
            row = conn.execute(
                """SELECT COUNT(*) as total_sessions,
                          COALESCE(SUM(total_blinks),0) as total_blinks,
                          COALESCE(SUM(total_yawns),0) as total_yawns,
                          COALESCE(SUM(total_drowsy_alerts),0) as total_drowsy_alerts,
                          COALESCE(AVG(final_score),0) as avg_score
                   FROM sessions"""
            ).fetchone()
            return dict(row)
