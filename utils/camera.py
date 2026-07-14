"""
Camera wrapper: captures frames from the webcam, runs them through the
DrowsinessDetector, and yields JPEG-encoded bytes for MJPEG streaming.
"""
import threading
import time
import cv2

import config


class VideoCamera:
    def __init__(self, detector, alarm_system, camera_index=config.CAMERA_INDEX):
        self.detector = detector
        self.alarm_system = alarm_system
        self.camera_index = camera_index

        self.cap = None
        self.running = False
        self.lock = threading.Lock()
        self.latest_frame = None
        self.latest_state = {}
        self.thread = None

    def start(self):
        if self.running:
            return
        self.cap = cv2.VideoCapture(self.camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        self.running = True
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        if self.cap:
            self.cap.release()
            self.cap = None

    def _capture_loop(self):
        while self.running and self.cap and self.cap.isOpened():
            success, frame = self.cap.read()
            if not success:
                time.sleep(0.05)
                continue

            frame = cv2.flip(frame, 1)
            annotated, state = self.detector.process_frame(frame)

            if state.get("alarm"):
                self.alarm_system.trigger()

            with self.lock:
                self.latest_frame = annotated
                self.latest_state = state

            time.sleep(0.01)

    def get_jpeg_frame(self):
        with self.lock:
            frame = self.latest_frame
        if frame is None:
            return None
        ok, buf = cv2.imencode(".jpg", frame)
        return buf.tobytes() if ok else None

    def get_state(self):
        with self.lock:
            return dict(self.latest_state)

    def mjpeg_generator(self):
        while self.running:
            jpeg = self.get_jpeg_frame()
            if jpeg is not None:
                yield (b"--frame\r\n"
                       b"Content-Type: image/jpeg\r\n\r\n" + jpeg + b"\r\n")
            time.sleep(0.03)
