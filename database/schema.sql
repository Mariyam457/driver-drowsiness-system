CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    driver_name TEXT DEFAULT 'Unknown',
    start_time TEXT NOT NULL,
    end_time TEXT,
    final_score INTEGER,
    total_blinks INTEGER DEFAULT 0,
    total_yawns INTEGER DEFAULT 0,
    total_drowsy_alerts INTEGER DEFAULT 0,
    total_distraction_alerts INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    event_type TEXT NOT NULL,         -- BLINK, YAWN, EYE_CLOSED_ALERT, HEAD_NOD_ALERT, DISTRACTION
    timestamp TEXT NOT NULL,
    ear_value REAL,
    mar_value REAL,
    score_at_event INTEGER,
    FOREIGN KEY (session_id) REFERENCES sessions (id)
);

CREATE TABLE IF NOT EXISTS score_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    timestamp TEXT NOT NULL,
    score INTEGER NOT NULL,
    FOREIGN KEY (session_id) REFERENCES sessions (id)
);
