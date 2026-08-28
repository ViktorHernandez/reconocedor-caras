from pathlib import Path
import cv2

from recognition import detect_faces_from_path

BASE_DIR = Path(__file__).resolve().parent
IMAGE_PATH = BASE_DIR / "images" / "test.jpg"
OUTPUT_PATH = BASE_DIR / "images" / "result.jpg"

if __name__ == "__main__":
    count = detect_faces_from_path(IMAGE_PATH, OUTPUT_PATH)
    print(f"Rostros detectados: {count}")
    print(f"Resultado guardado en: {OUTPUT_PATH}")
