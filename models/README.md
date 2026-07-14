# Optional: Deep-Learning Eye-State Model (TensorFlow)

The main detection pipeline (`detection/eye_detector.py`) already detects
blinks and sustained eye closure in real time using the geometric **Eye
Aspect Ratio (EAR)** from MediaPipe landmarks — no training data or GPU
required.

This folder provides an **optional** TensorFlow/Keras CNN you can train as
a supplementary or alternative signal (e.g. to be more robust to glasses,
lighting, or partial occlusion):

1. Gather an open/closed eye dataset (e.g. MRL Eye Dataset, CEW Dataset),
   arranged as:
   ```
   dataset/train/open/*.jpg
   dataset/train/closed/*.jpg
   dataset/val/open/*.jpg
   dataset/val/closed/*.jpg
   ```
2. Train:
   ```
   python models/train_eye_state_model.py --data_dir ./dataset --epochs 15
   ```
   This produces `models/eye_state_model.h5`.
3. Use `models/eye_state_model.py`'s `EyeStateClassifier` in your own
   pipeline by cropping the eye region (using the eye landmark points
   already returned by `EyeDetector.update()`) and calling `.predict()`.

If `eye_state_model.h5` is not present, `EyeStateClassifier.available` is
`False` and the rest of the system continues to work unaffected via EAR.
