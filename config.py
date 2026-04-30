import os
import sys


def _base_path():
	return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


def _resolve_tesseract_root():
	bundled_root = os.path.join(_base_path(), "tesseract")
	if os.path.exists(os.path.join(bundled_root, "tesseract.exe")):
		return bundled_root

	candidates = [
		r"C:\Program Files\Tesseract-OCR",
		r"C:\Program Files (x86)\Tesseract-OCR",
	]

	for candidate in candidates:
		if os.path.exists(os.path.join(candidate, "tesseract.exe")):
			return candidate

	return None


TESSERACT_ROOT = _resolve_tesseract_root()
TESSERACT_PATH = os.path.join(TESSERACT_ROOT, "tesseract.exe") if TESSERACT_ROOT else None
TESSDATA_PREFIX = os.path.join(TESSERACT_ROOT, "tessdata") if TESSERACT_ROOT else None

CAMERA_INDEX = 0
TEMP_IMAGE_PATH = "temp.jpg"
EXCEL_PATH = "output/results.xlsx"

OCR_PRIMARY_CONFIG = (
	"--oem 3 --psm 6 "
	"-c preserve_interword_spaces=1 "
	"-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789/-"
)

OCR_FALLBACK_CONFIG = (
	"--oem 3 --psm 11 "
	"-c preserve_interword_spaces=1 "
	"-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789/-"
)