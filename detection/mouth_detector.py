"""
Yawning detection using the Mouth Aspect Ratio (MAR) computed from
MediaPipe FaceMesh landmarks.
"""
import math
import config

TOP_LIP = 13
BOTTOM_LIP = 14
LEFT_CORNER = 78
RIGHT_CORNER = 308


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class MouthDetector:
    """Tracks mouth-open state, yawn counts, and sustained-yawn alerts."""

    def __init__(self,
                 mar_threshold=config.MAR_THRESHOLD,
                 consec_frames=config.YAWN_CONSEC_FRAMES):
        self.mar_threshold = mar_threshold
        self.consec_frames = consec_frames

        self.open_frame_count = 0
        self.yawn_count = 0
        self.yawn_alert_active = False
        self.last_mar = 0.0

    def update(self, landmarks_px):
        top = landmarks_px[TOP_LIP]
        bottom = landmarks_px[BOTTOM_LIP]
        left = landmarks_px[LEFT_CORNER]
        right = landmarks_px[RIGHT_CORNER]

        vertical = _dist(top, bottom)
        horizontal = _dist(left, right)
        mar = vertical / horizontal if horizontal != 0 else 0.0
        self.last_mar = mar

        is_open = mar > self.mar_threshold
        new_yawn_alert = False

        if is_open:
            self.open_frame_count += 1
            if (self.open_frame_count == self.consec_frames
                    and not self.yawn_alert_active):
                self.yawn_alert_active = True
                self.yawn_count += 1
                new_yawn_alert = True
        else:
            self.open_frame_count = 0
            self.yawn_alert_active = False

        return {
            "mar": round(mar, 3),
            "is_open": is_open,
            "yawn_count": self.yawn_count,
            "yawn_alert_active": self.yawn_alert_active,
            "new_yawn_alert": new_yawn_alert,
            "mouth_points": (top, bottom, left, right),
        }

    def reset(self):
        self.open_frame_count = 0
        self.yawn_count = 0
        self.yawn_alert_active = False
