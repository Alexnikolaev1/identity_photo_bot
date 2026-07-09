"""Извлечение углов головы из InsightFace Face без жёсткой зависимости от пакета."""
from __future__ import annotations

from typing import Any

import numpy as np

from logger import logger


def extract_face_pose(face: Any) -> tuple[float, float, float]:
    """Возвращает (yaw, pitch, roll). pose может быть None без модуля landmark_3d."""
    if getattr(face, "pose", None) is not None:
        yaw, pitch, roll = face.pose
        return float(yaw), float(pitch), float(roll)

    kps = getattr(face, "kps", None)
    if kps is not None and len(kps) >= 3:
        nose = kps[2]
        left_eye = kps[0]
        right_eye = kps[1]
        eye_dist = max(float(np.linalg.norm(right_eye - left_eye)), 1.0)
        yaw = float((nose[0] - (left_eye[0] + right_eye[0]) / 2) / eye_dist * 30)
        pitch = float((nose[1] - (left_eye[1] + right_eye[1]) / 2) / eye_dist * 30)
        return yaw, pitch, 0.0

    logger.debug("Pose недоступен — пропускаем проверку углов головы")
    return 0.0, 0.0, 0.0
