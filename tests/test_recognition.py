import cv2
import numpy as np

from recognition import detect_faces

def test_detect_faces_without_faces():
    image = np.zeros((300, 300, 3), dtype=np.uint8)
    result, count = detect_faces(image)
    assert result.shape == image.shape
    assert count == 0

def test_detect_faces_returns_copy():
    image = np.full((200, 200, 3), 255, dtype=np.uint8)
    result, _ = detect_faces(image)
    assert result is not image
    assert cv2.norm(result, image, cv2.NORM_INF) == 0
