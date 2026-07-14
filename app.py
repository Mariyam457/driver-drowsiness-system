"""
Flask application: live camera monitoring, REST status API, dashboard,
and session history for the AI Driver Drowsiness Detection System.
"""
from flask import Flask, render_template, Response, jsonify, request

import config
from database.db_manager import DBManager
from detection.drowsiness_detector import DrowsinessDetector
from alerts.alarm import AlarmSystem
from utils.camera import VideoCamera

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY

db = DBManager()
alarm_system = AlarmSystem()

current_session_id = {"id": None}


def handle_event(event_type, data):
    if current_session_id["id"] is not None:
        db.log_event(
            current_session_id["id"], event_type,
            ear=data.get("ear"), mar=data.get("mar"), score=data.get("score"),
        )


detector = DrowsinessDetector(on_event=handle_event)
camera = VideoCamera(detector, alarm_system)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/history")
def history():
    sessions = db.get_sessions()
    return render_template("history.html", sessions=sessions)


@app.route("/video_feed")
def video_feed():
    return Response(camera.mjpeg_generator(),
                     mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/api/start_session", methods=["POST"])
def start_session():
    driver_name = "Unknown"
    if request.is_json:
        driver_name = request.json.get("driver_name", "Unknown")
    detector.reset()
    session_id = db.create_session(driver_name)
    current_session_id["id"] = session_id
    camera.start()
    return jsonify({"session_id": session_id, "status": "started"})


@app.route("/api/end_session", methods=["POST"])
def end_session():
    session_id = current_session_id["id"]
    if session_id is not None:
        db.end_session(session_id, detector.score_manager.score, detector.totals)
    camera.stop()
    current_session_id["id"] = None
    return jsonify({"status": "stopped"})


@app.route("/api/status")
def status():
    state = camera.get_state()
    score = state.get("score", config.SCORE_START)
    if current_session_id["id"] is not None:
        db.log_score(current_session_id["id"], score)
    return jsonify({
        "session_id": current_session_id["id"],
        "camera_running": camera.running,
        **state,
    })


@app.route("/api/history/<int:session_id>")
def session_history(session_id):
    events = db.get_events(session_id)
    score_history = db.get_score_history(session_id)
    session = db.get_session(session_id)
    return jsonify({"session": session, "events": events, "score_history": score_history})


@app.route("/api/latest_session")
def latest_session():
    sessions = db.get_sessions(limit=1)
    return jsonify(sessions[0] if sessions else {})


@app.route("/api/summary")
def summary():
    return jsonify(db.get_summary_stats())


if __name__ == "__main__":
    app.run(
        debug=config.DEBUG,
        use_reloader=False,
        host="0.0.0.0",
        port=5000,
        threaded=True
    )
