"""
Eye blink detection using the Eye Aspect Ratio (EAR) computed from
MediaPipe FaceMesh landmarks.
"""
import math
import config

LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _ear(points):
    p1, p2, p3, p4, p5, p6 = points
    vertical = _dist(p2, p6) + _dist(p3, p5)
    horizontal = 2.0 * _dist(p1, p4)
    if horizontal == 0:
        return 0.0
    return vertical / horizontal


class EyeDetector:
    """Tracks eye closure state, blink counts, and sustained-closure alerts."""

    def __init__(self,
                 ear_threshold=config.EAR_THRESHOLD,
                 consec_frames=config.EAR_CONSEC_FRAMES,
                 blink_min_frames=config.BLINK_CONSEC_FRAMES):
        self.ear_threshold = ear_threshold
        self.consec_frames = consec_frames
        self.blink_min_frames = blink_min_frames

        self.closed_frame_count = 0
        self.blink_count = 0
        self.drowsy_alert_active = False
        self.last_ear = 0.3

    def update(self, landmarks_px):
        """landmarks_px: list of (x, y) pixel coordinates for all 468 landmarks."""
        left_pts = [landmarks_px[i] for i in LEFT_EYE]
        right_pts = [landmarks_px[i] for i in RIGHT_EYE]

        left_ear = _ear(left_pts)
        right_ear = _ear(right_pts)
        ear = (left_ear + right_ear) / 2.0
        self.last_ear = ear

        is_closed = ear < self.ear_threshold
        new_blink = False
        new_drowsy_alert = False

        if is_closed:
            self.closed_frame_count += 1
            if (self.closed_frame_count == self.consec_frames
                    and not self.drowsy_alert_active):
                self.drowsy_alert_active = True
                new_drowsy_alert = True
        else:
            if self.blink_min_frames <= self.closed_frame_count < self.consec_frames:
                self.blink_count += 1
                new_blink = True
            self.closed_frame_count = 0
            self.drowsy_alert_active = False

        return {
            "ear": round(ear, 3),
            "is_closed": is_closed,
            "blink_count": self.blink_count,
            "new_blink": new_blink,
            "drowsy_alert_active": self.drowsy_alert_active,
            "new_drowsy_alert": new_drowsy_alert,
            "left_eye_points": left_pts,
            "right_eye_points": right_pts,
        }

    def reset(self):
        self.closed_frame_count = 0
        self.blink_count = 0
        self.drowsy_alert_active = False
