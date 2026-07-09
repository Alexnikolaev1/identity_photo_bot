"""Тесты извлечения pose."""
from types import SimpleNamespace

import numpy as np

from utils.pose_utils import extract_face_pose


def test_extract_pose_from_pose_attribute():
    face = SimpleNamespace(pose=np.array([5.0, -3.0, 1.0]), kps=None)
    yaw, pitch, roll = extract_face_pose(face)
    assert yaw == 5.0
    assert pitch == -3.0
    assert roll == 1.0


def test_extract_pose_fallback_from_landmarks():
    face = SimpleNamespace(
        pose=None,
        kps=np.array([
            [100.0, 100.0],
            [200.0, 100.0],
            [150.0, 130.0],
            [120.0, 160.0],
            [180.0, 160.0],
        ]),
    )
    yaw, pitch, roll = extract_face_pose(face)
    assert isinstance(yaw, float)
    assert isinstance(pitch, float)
    assert roll == 0.0


def test_extract_pose_none_defaults():
    face = SimpleNamespace(pose=None, kps=None)
    yaw, pitch, roll = extract_face_pose(face)
    assert (yaw, pitch, roll) == (0.0, 0.0, 0.0)
