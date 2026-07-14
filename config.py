"""
Configuration settings for the AI Driver Drowsiness Detection System.
All tunable thresholds live here so they can be adjusted without touching
detection logic.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------- Camera ----------------
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# ---------------- Eye Blink / EAR ----------------
EAR_THRESHOLD = 0.21          # below this -> eye considered closed
EAR_CONSEC_FRAMES = 20        # consecutive closed-eye frames to trigger drowsy alert (~0.6s @30fps)
BLINK_CONSEC_FRAMES = 2       # minimum frames closed to count as a normal blink

# ---------------- Yawning / MAR ----------------
MAR_THRESHOLD = 0.6
YAWN_CONSEC_FRAMES = 15

# ---------------- Head Pose ----------------
HEAD_PITCH_THRESHOLD = 15.0   # degrees, nodding down
HEAD_YAW_THRESHOLD = 35.0     # degrees, looking away
HEAD_CONSEC_FRAMES = 20

# ---------------- Alarm ----------------
ALARM_SOUND_PATH = os.path.join(BASE_DIR, "static", "sounds", "alarm.wav")
ALARM_COOLDOWN_SECONDS = 3

# ---------------- Scoring ----------------
SCORE_START = 100
SCORE_MAX = 100
SCORE_MIN = 0
SCORE_PENALTY_EYE = 15
SCORE_PENALTY_YAWN = 10
SCORE_PENALTY_HEAD = 10
SCORE_RECOVERY_PER_TICK = 1
SCORE_RECOVERY_INTERVAL_SECONDS = 5

RISK_LEVELS = {
    "SAFE": (80, 100),
    "MODERATE": (50, 79),
    "RISK": (20, 49),
    "CRITICAL": (0, 19),
}

# ---------------- Database ----------------
DB_PATH = os.path.join(BASE_DIR, "data", "drowsiness.db")

# ---------------- Flask ----------------
SECRET_KEY = "change-this-secret-key"
DEBUG = True
