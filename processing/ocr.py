import os

import pytesseract

from config import OCR_FALLBACK_CONFIG, OCR_PRIMARY_CONFIG, TESSERACT_PATH, TESSDATA_PREFIX

if TESSERACT_PATH:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

if TESSDATA_PREFIX:
    os.environ.setdefault("TESSDATA_PREFIX", TESSDATA_PREFIX)

def extract_text(image):
    if image is None:
        raise ValueError("No image supplied for OCR")

    primary_text = pytesseract.image_to_string(image, config=OCR_PRIMARY_CONFIG)
    fallback_text = pytesseract.image_to_string(image, config=OCR_FALLBACK_CONFIG)

    return _best_text(primary_text, fallback_text)


def _score_text(text):
    normalized = " ".join(text.split())
    digit_count = sum(character.isdigit() for character in normalized)
    alpha_count = sum(character.isalpha() for character in normalized)
    return digit_count * 3 + alpha_count + len(normalized)


def _best_text(*candidates):
    best_candidate = ""
    best_score = -1

    for candidate in candidates:
        score = _score_text(candidate)
        if score > best_score:
            best_candidate = candidate
            best_score = score

    return best_candidate.strip()