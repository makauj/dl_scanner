import os

from kivy.utils import platform


def extract_text_from_image(image_path):
    if not image_path or not os.path.exists(image_path):
        raise FileNotFoundError("Captured image was not found")

    if platform == "android":
        return _extract_text_with_mlkit(image_path)

    return _extract_text_with_tesseract(image_path)


def _extract_text_with_tesseract(image_path):
    import pytesseract
    from PIL import Image

    tesseract_path = os.getenv("TESSERACT_PATH")
    if tesseract_path:
        pytesseract.pytesseract.tesseract_cmd = tesseract_path

    return pytesseract.image_to_string(Image.open(image_path))


def _extract_text_with_mlkit(image_path):
    from jnius import autoclass
    from jnius import PythonJavaClass
    from jnius import java_method
    import threading

    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    File = autoclass("java.io.File")
    Uri = autoclass("android.net.Uri")
    InputImage = autoclass("com.google.mlkit.vision.common.InputImage")
    TextRecognition = autoclass("com.google.mlkit.vision.text.TextRecognition")
    TextRecognizerOptions = autoclass("com.google.mlkit.vision.text.latin.TextRecognizerOptions")

    activity = PythonActivity.mActivity
    image = InputImage.fromFilePath(activity, Uri.fromFile(File(image_path)))
    recognizer = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)

    result = {"text": "", "error": None}
    finished = threading.Event()

    class SuccessListener(PythonJavaClass):
        __javainterfaces__ = ["com/google/android/gms/tasks/OnSuccessListener"]
        __javacontext__ = "app"

        @java_method("(Ljava/lang/Object;)V")
        def onSuccess(self, text):
            try:
                result["text"] = text.getText() if text else ""
            finally:
                finished.set()

    class FailureListener(PythonJavaClass):
        __javainterfaces__ = ["com/google/android/gms/tasks/OnFailureListener"]
        __javacontext__ = "app"

        @java_method("(Ljava/lang/Exception;)V")
        def onFailure(self, error):
            try:
                result["error"] = RuntimeError(str(error))
            finally:
                finished.set()

    success_listener = SuccessListener()
    failure_listener = FailureListener()

    try:
        task = recognizer.process(image)
        task.addOnSuccessListener(success_listener)
        task.addOnFailureListener(failure_listener)

        if not finished.wait(timeout=20):
            raise TimeoutError("OCR timed out")

        if result["error"]:
            raise result["error"]

        return result["text"]
    finally:
        recognizer.close()
