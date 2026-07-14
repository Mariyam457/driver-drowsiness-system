"""
OPTIONAL: Inference wrapper for the trained TensorFlow eye-state CNN.
Falls back gracefully if no trained model file is present, since the
primary detection pipeline already works via MediaPipe + EAR without it.
"""
import os
import numpy as np
import cv2

MODEL_PATH = os.path.join(os.path.dirname(__file__), "eye_state_model.h5")


class EyeStateClassifier:
    def __init__(self, model_path=MODEL_PATH, img_size=64):
        self.img_size = img_size
        self.model = None
        if os.path.exists(model_path):
            import tensorflow as tf
            self.model = tf.keras.models.load_model(model_path)

    @property
    def available(self):
        return self.model is not None

    def predict(self, eye_crop_bgr):
        """eye_crop_bgr: cropped BGR image of a single eye.
        Returns probability of eye being OPEN (0=closed .. 1=open), or None
        if no trained model is loaded."""
        if self.model is None:
            return None
        gray = cv2.cvtColor(eye_crop_bgr, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (self.img_size, self.img_size))
        normalized = resized.astype("float32") / 255.0
        batch = np.expand_dims(np.expand_dims(normalized, axis=-1), axis=0)
        prob_open = float(self.model.predict(batch, verbose=0)[0][0])
        return prob_open
