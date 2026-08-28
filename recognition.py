from pathlib import Path
import cv2

BASE_DIR = Path(__file__).resolve().parent
CASCADE_PATH = BASE_DIR / "models" / "haarcascade_frontalface_default.xml"

class FaceDetectionError(Exception):
    pass

def load_detector():
    detector = cv2.CascadeClassifier(str(CASCADE_PATH))
    if detector.empty():
        raise FaceDetectionError("No se pudo cargar el clasificador facial.")
    return detector

def detect_faces(image, scale_factor=1.1, min_neighbors=5, min_size=(30, 30)):
    if image is None or image.size == 0:
        raise FaceDetectionError("La imagen no es valida.")

    if scale_factor <= 1.0:
        raise FaceDetectionError("scale_factor debe ser mayor que 1.0.")
    if min_neighbors < 1:
        raise FaceDetectionError("min_neighbors debe ser mayor o igual a 1.")

    detector = load_detector()
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = detector.detectMultiScale(
        gray,
        scaleFactor=scale_factor,
        minNeighbors=min_neighbors,
        minSize=min_size
    )

    result = image.copy()
    for x, y, w, h in faces:
        cv2.rectangle(result, (x, y), (x + w, y + h), (255, 0, 0), 2)

    return result, len(faces)

def detect_faces_from_path(image_path, output_path):
    image = cv2.imread(str(image_path))
    if image is None:
        raise FaceDetectionError("No se pudo leer la imagen de entrada.")
    result, count = detect_faces(image)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(output_path), result):
        raise FaceDetectionError("No se pudo guardar la imagen de resultado.")
    return count
