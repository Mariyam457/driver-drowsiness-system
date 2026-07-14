"""
Head pose estimation (pitch / yaw / roll) using OpenCV solvePnP with a
generic 3D face model mapped to MediaPipe FaceMesh landmarks.
"""
import numpy as np
import cv2
import config

# MediaPipe landmark indices used for the 6-point pose model
NOSE_TIP = 1
CHIN = 152
LEFT_EYE_CORNER = 33
RIGHT_EYE_CORNER = 263
LEFT_MOUTH_CORNER = 61
RIGHT_MOUTH_CORNER = 291

# Generic 3D face model (arbitrary units, approx. millimeters)
MODEL_POINTS = np.array([
    (0.0, 0.0, 0.0),          # Nose tip
    (0.0, -330.0, -65.0),     # Chin
    (-225.0, 170.0, -135.0),  # Left eye corner
    (225.0, 170.0, -135.0),   # Right eye corner
    (-150.0, -150.0, -125.0), # Left mouth corner
    (150.0, -150.0, -125.0),  # Right mouth corner
], dtype=np.float64)

POSE_INDICES = [NOSE_TIP, CHIN, LEFT_EYE_CORNER, RIGHT_EYE_CORNER,
                LEFT_MOUTH_CORNER, RIGHT_MOUTH_CORNER]


def _rotation_matrix_to_euler(R):
    sy = np.sqrt(R[0, 0] ** 2 + R[1, 0] ** 2)
    singular = sy < 1e-6
    if not singular:
        pitch = np.arctan2(R[2, 1], R[2, 2])
        yaw = np.arctan2(-R[2, 0], sy)
        roll = np.arctan2(R[1, 0], R[0, 0])
    else:
        pitch = np.arctan2(-R[1, 2], R[1, 1])
        yaw = np.arctan2(-R[2, 0], sy)
        roll = 0
    return np.degrees(pitch), np.degrees(yaw), np.degrees(roll)


class HeadPoseEstimator:
    """Estimates head pitch/yaw/roll and flags sustained nodding/distraction."""

    def __init__(self, frame_w, frame_h,
                 pitch_threshold=config.HEAD_PITCH_THRESHOLD,
                 yaw_threshold=config.HEAD_YAW_THRESHOLD,
                 consec_frames=config.HEAD_CONSEC_FRAMES):
        self.frame_w = frame_w
        self.frame_h = frame_h
        self.pitch_threshold = pitch_threshold
        self.yaw_threshold = yaw_threshold
        self.consec_frames = consec_frames

        focal_length = frame_w
        center = (frame_w / 2, frame_h / 2)
        self.camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1],
        ], dtype=np.float64)
        self.dist_coeffs = np.zeros((4, 1))

        self.nod_frame_count = 0
        self.distraction_frame_count = 0
        self.nod_alert_active = False
        self.distraction_alert_active = False

    def update(self, landmarks_px):
        image_points = np.array(
            [landmarks_px[i] for i in POSE_INDICES], dtype=np.float64
        )

        success, rotation_vector, _ = cv2.solvePnP(
            MODEL_POINTS, image_points, self.camera_matrix, self.dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE,
        )

        if not success:
            return {"pitch": 0.0, "yaw": 0.0, "roll": 0.0,
                    "nod_alert_active": False, "new_nod_alert": False,
                    "distraction_alert_active": False, "new_distraction_alert": False}

        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
        pitch, yaw, roll = _rotation_matrix_to_euler(rotation_matrix)

        nodding_down = abs(pitch) > self.pitch_threshold
        looking_away = abs(yaw) > self.yaw_threshold

        new_nod_alert = False
        if nodding_down:
            self.nod_frame_count += 1
            if self.nod_frame_count == self.consec_frames and not self.nod_alert_active:
                self.nod_alert_active = True
                new_nod_alert = True
        else:
            self.nod_frame_count = 0
            self.nod_alert_active = False

        new_distraction_alert = False
        if looking_away:
            self.distraction_frame_count += 1
            if (self.distraction_frame_count == self.consec_frames
                    and not self.distraction_alert_active):
                self.distraction_alert_active = True
                new_distraction_alert = True
        else:
            self.distraction_frame_count = 0
            self.distraction_alert_active = False

        return {
            "pitch": round(float(pitch), 2),
            "yaw": round(float(yaw), 2),
            "roll": round(float(roll), 2),
            "nod_alert_active": self.nod_alert_active,
            "new_nod_alert": new_nod_alert,
            "distraction_alert_active": self.distraction_alert_active,
            "new_distraction_alert": new_distraction_alert,
        }

    def reset(self):
        self.nod_frame_count = 0
        self.distraction_frame_count = 0
        self.nod_alert_active = False
        self.distraction_alert_active = False
