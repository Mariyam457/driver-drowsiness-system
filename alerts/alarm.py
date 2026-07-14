"""
Alarm system: plays an alert sound when sustained drowsiness is detected,
with a cooldown so it doesn't spam continuously.
"""
import time
import threading
import os

import config

try:
    import pygame
    _PYGAME_AVAILABLE = True
except ImportError:
    _PYGAME_AVAILABLE = False


class AlarmSystem:
    def __init__(self, sound_path=config.ALARM_SOUND_PATH,
                 cooldown=config.ALARM_COOLDOWN_SECONDS):
        self.sound_path = sound_path
        self.cooldown = cooldown
        self._last_played = 0
        self._lock = threading.Lock()
        self._sound = None

        if _PYGAME_AVAILABLE and os.path.exists(sound_path):
            pygame.mixer.init()
            self._sound = pygame.mixer.Sound(sound_path)

    def trigger(self):
        """Play the alarm sound if cooldown has elapsed. Non-blocking."""
        now = time.time()
        with self._lock:
            if now - self._last_played < self.cooldown:
                return False
            self._last_played = now

        threading.Thread(target=self._play, daemon=True).start()
        return True

    def _play(self):
        if self._sound is not None:
            self._sound.play()
        else:
            # Fallback: terminal bell if pygame/sound file unavailable
            print("\a")
