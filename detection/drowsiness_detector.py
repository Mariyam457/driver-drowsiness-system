"""
Main orchestrator: runs MediaPipe FaceMesh on each frame, combines the
eye, mouth, and head-pose detectors, updates the driver score, fires the
alarm/logs events, and draws the annotated overlay frame.
"""
import cv2
import mediapipe as mp

import config
from detection.eye_detector import EyeDetector
from detection.mouth_detector import MouthDetector
from detection.head_pose import HeadPoseEstimator
from detection.scoring import DriverScoreManager


class DrowsinessDetector:
    def __init__(self, frame_w=config.FRAME_WIDTH, frame_h=config.FRAME_HEIGHT,
                 on_event=None):
        """on_event(event_type:str, data:dict) is called whenever a loggable
        event (blink, yawn, alert) occurs."""
        self.frame_w = frame_w
        self.frame_h = frame_h
        self.on_event = on_event or (lambda *a, **k: None)

        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        self.eye_detector = EyeDetector()
        self.mouth_detector = MouthDetector()
        self.head_pose = HeadPoseEstimator(frame_w, frame_h)
        self.score_manager = DriverScoreManager()

        self.face_found = False
        self.alarm_active = False
        self.totals = {"blinks": 0, "yawns": 0, "drowsy_alerts": 0, "distraction_alerts": 0}

    # ------------------------------------------------------------------
    def process_frame(self, frame):
        """frame: BGR numpy array. Returns (annotated_frame, state_dict)."""
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb)

        state = {
            "face_found": False,
            "ear": None, "mar": None,
            "pitch": None, "yaw": None, "roll": None,
            "blink_count": self.eye_detector.blink_count,
            "yawn_count": self.mouth_detector.yawn_count,
            "score": self.score_manager.score,
            "risk_level": self.score_manager.risk_level(),
            "alarm": False,
            "alerts": [],
        }

        if results.multi_face_landmarks:
            self.face_found = True
            state["face_found"] = True
            landmarks = results.multi_face_landmarks[0].landmark
            landmarks_px = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]

            eye_state = self.eye_detector.update(landmarks_px)
            mouth_state = self.mouth_detector.update(landmarks_px)
            pose_state = self.head_pose.update(landmarks_px)

            self.score_manager.tick_recovery()

            if eye_state["new_blink"]:
                self.totals["blinks"] += 1
                self.on_event("BLINK", {"ear": eye_state["ear"]})

            if eye_state["new_drowsy_alert"]:
                self.totals["drowsy_alerts"] += 1
                self.score_manager.penalize_eye()
                state["alerts"].append("EYES_CLOSED")
                self.on_event("EYE_CLOSED_ALERT", {
                    "ear": eye_state["ear"], "score": self.score_manager.score})

            if mouth_state["new_yawn_alert"]:
                self.totals["yawns"] += 1
                self.score_manager.penalize_yawn()
                state["alerts"].append("YAWNING")
                self.on_event("YAWN", {
                    "mar": mouth_state["mar"], "score": self.score_manager.score})

            if pose_state["new_nod_alert"]:
                self.totals["drowsy_alerts"] += 1
                self.score_manager.penalize_head()
                state["alerts"].append("HEAD_NODDING")
                self.on_event("HEAD_NOD_ALERT", {
                    "pitch": pose_state["pitch"], "score": self.score_manager.score})

            if pose_state["new_distraction_alert"]:
                self.totals["distraction_alerts"] += 1
                state["alerts"].append("DISTRACTED")
                self.on_event("DISTRACTION", {
                    "yaw": pose_state["yaw"], "score": self.score_manager.score})

            self.alarm_active = (
                eye_state["drowsy_alert_active"]
                or mouth_state["yawn_alert_active"]
                or pose_state["nod_alert_active"]
            )

            state.update({
                "ear": eye_state["ear"], "mar": mouth_state["mar"],
                "pitch": pose_state["pitch"], "yaw": pose_state["yaw"],
                "roll": pose_state["roll"],
                "blink_count": self.eye_detector.blink_count,
                "yawn_count": self.mouth_detector.yawn_count,
                "score": self.score_manager.score,
                "risk_level": self.score_manager.risk_level(),
                "alarm": self.alarm_active,
            })

            frame = self._draw_overlay(frame, eye_state, mouth_state, pose_state, state)
        else:
            self.face_found = False
            self.alarm_active = False
            cv2.putText(frame, "No face detected", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        return frame, state

    # ------------------------------------------------------------------
    def _draw_overlay(self, frame, eye_state, mouth_state, pose_state, state):
        for pt in eye_state["left_eye_points"] + eye_state["right_eye_points"]:
            cv2.circle(frame, pt, 2, (0, 255, 0), -1)
        for pt in mouth_state["mouth_points"]:
            cv2.circle(frame, pt, 2, (0, 255, 255), -1)

        y = 30
        color = (0, 0, 255) if state["alarm"] else (0, 200, 0)
        cv2.putText(frame, f"EAR: {state['ear']:.2f}  MAR: {state['mar']:.2f}",
                    (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        y += 25
        cv2.putText(frame, f"Pitch: {state['pitch']:.1f}  Yaw: {state['yaw']:.1f}",
                    (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        y += 25
        cv2.putText(frame, f"Score: {state['score']}  Risk: {state['risk_level']}",
                    (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        if state["alarm"]:
            cv2.putText(frame, "DROWSINESS ALERT!", (10, frame.shape[0] - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 3)
        return frame

    # ------------------------------------------------------------------
    def reset(self):
        self.eye_detector.reset()
        self.mouth_detector.reset()
        self.head_pose.reset()
        self.score_manager.reset()
        self.totals = {"blinks": 0, "yawns": 0, "drowsy_alerts": 0, "distraction_alerts": 0}

    def close(self):
        self.face_mesh.close()
