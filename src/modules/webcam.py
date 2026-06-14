"""Webcam modülü."""

from __future__ import annotations

import io

import cv2
from PIL import Image

from src.core.logger import logger


def capture_webcam() -> bytes:
    """Webcam'den fotoğraf çek ve JPEG olarak döndür."""
    logger.info("Webcam fotoğrafı çekiliyor...")
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        raise RuntimeError("Webcam açılamadı. Kamera bağlı mı?")

    try:
        # Birkaç kare atla (kamera ısınması)
        for _ in range(5):
            cap.read()

        ret, frame = cap.read()
        if not ret or frame is None:
            raise RuntimeError("Webcam'den görüntü alınamadı")

        # BGR -> RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)

        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=85)
        buffer.seek(0)
        return buffer.getvalue()
    finally:
        cap.release()


def is_webcam_available() -> bool:
    """Webcam kullanılabilir mi kontrol et."""
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        return False
    cap.release()
    return True
