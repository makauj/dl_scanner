import cv2
from config import CAMERA_INDEX, TEMP_IMAGE_PATH

def capture_image():
    cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():
        raise RuntimeError("Camera not accessible")

    print("Press SPACE to capture image")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                raise RuntimeError("Failed to read frame from camera")

            cv2.imshow("Capture", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == 32:
                if not cv2.imwrite(TEMP_IMAGE_PATH, frame):
                    raise RuntimeError("Failed to save captured image")
                print("Image captured")
                return TEMP_IMAGE_PATH

            if key == 27:
                print("Capture cancelled")
                return None
    finally:
        cap.release()
        cv2.destroyAllWindows()