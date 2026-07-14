# 🚗 AI Driver Drowsiness Detection System

A real-time, AI-powered driver monitoring system that detects eye closure
(blinking), yawning, and unsafe head poses from a live webcam feed, scores
driver alertness, raises audible alarms, and visualizes everything on a
Flask web dashboard backed by SQLite.

## Features

- **Eye blink detection** — Eye Aspect Ratio (EAR) via MediaPipe FaceMesh
- **Yawning detection** — Mouth Aspect Ratio (MAR)
- **Head pose estimation** — pitch / yaw / roll via OpenCV `solvePnP`
- **Alarm system** — non-blocking audio alert with cooldown, self-generated
  WAV tone (no external asset needed)
- **Driver score** — live alertness score (0–100) with risk levels
  (Safe / Moderate / Risk / Critical)
- **Dashboard** — live metrics, score-over-time chart, summary stats
- **Camera monitoring** — MJPEG live video stream in-browser
- **Session history** — every session, event, and score snapshot logged to
  SQLite
- **Optional deep-learning extension** — bring-your-own TensorFlow CNN for
  eye-state classification (`models/`)

## Tech Stack

Python · OpenCV · MediaPipe · TensorFlow (optional) · Flask · SQLite ·
Bootstrap 5 · Chart.js

## Project Structure

```
drowsiness_detection_system/
├── app.py                      # Flask entry point
├── config.py                   # All tunable thresholds/settings
├── requirements.txt
├── database/
│   ├── db_manager.py           # SQLite access layer
│   └── schema.sql
├── detection/
│   ├── eye_detector.py         # EAR-based blink/closure detection
│   ├── mouth_detector.py       # MAR-based yawn detection
│   ├── head_pose.py            # solvePnP head pose estimation
│   ├── scoring.py              # Driver alertness scoring
│   └── drowsiness_detector.py  # Orchestrates the above + overlay drawing
├── alerts/
│   └── alarm.py                # Non-blocking sound alarm
├── utils/
│   ├── camera.py                # Threaded webcam capture + MJPEG stream
│   └── generate_alarm.py        # Synthesizes static/sounds/alarm.wav
├── models/                      # OPTIONAL TensorFlow CNN extension
│   ├── train_eye_state_model.py
│   ├── eye_state_model.py
│   └── README.md
├── templates/                   # Flask/Jinja2 HTML
│   ├── base.html
│   ├── index.html               # Live monitor page
│   ├── dashboard.html
│   └── history.html
├── static/
│   ├── css/style.css
│   ├── js/live.js
│   ├── js/dashboard.js
│   └── sounds/alarm.wav         # pre-generated, see Setup
└── data/
    └── drowsiness.db            # created automatically at first run
```

## Setup

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Already included, but regenerate any time)
python utils/generate_alarm.py

# 4. Run the app
python app.py
```

Then open **http://localhost:5000** in your browser, grant camera
permission, and click **Start Monitoring**.

## How It Works

1. **MediaPipe FaceMesh** extracts 468 facial landmarks per frame.
2. **EAR** (Eye Aspect Ratio) is computed from 6 landmarks per eye; if it
   stays below threshold for N consecutive frames, an "eyes closed" alert
   fires.
3. **MAR** (Mouth Aspect Ratio) is computed from lip landmarks; sustained
   high MAR triggers a yawn event.
4. **Head pose** is estimated by solving the Perspective-n-Point problem
   between a generic 3D face model and the 2D landmarks, giving
   pitch/yaw/roll in degrees; sustained head-down nodding triggers an
   alert.
5. Each alert **penalizes the driver score**; the score slowly recovers
   during periods of normal/alert driving.
6. Sustained drowsiness (any active alert) **triggers the alarm system**,
   which plays an audio tone (cooldown-limited, non-blocking).
7. All events, blinks, yawns, and score snapshots are **logged to SQLite**
   and surfaced on the dashboard/history pages.

## Configuration

All thresholds (EAR/MAR cutoffs, consecutive-frame counts, score penalties,
camera index/resolution, etc.) live in `config.py` — tune them for your
camera and lighting conditions.

## Tuning Tips

- If blinks are missed: lower `EAR_THRESHOLD` slightly or check camera
  lighting.
- If alarms fire too eagerly during normal blinking: raise
  `EAR_CONSEC_FRAMES`.
- Head pose accuracy depends on a roughly frontal camera mount; recalibrate
  `HEAD_PITCH_THRESHOLD` / `HEAD_YAW_THRESHOLD` for your seating position.

## Possible Extensions

- Swap/augment EAR with the optional TensorFlow CNN in `models/`
- Add multi-driver face recognition for profile-specific baselines
- Push live alerts to a companion mobile app via WebSockets
- Deploy on an embedded board (Raspberry Pi / Jetson Nano) with a
  dash-mounted camera

## Resume Bullet

> Developed an AI-powered driver drowsiness detection system using OpenCV
> and MediaPipe, achieving real-time eye blink and yawning detection with
> alert generation.

## License

MIT — use freely for learning, portfolio, or further development.
