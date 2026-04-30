from camera.capture import capture_image
from processing.preprocess import preprocess_image
from processing.ocr import extract_text
from extraction.id_parser import extract_id_number
from utils.cleanup import delete_file

import os
import sys
import pandas as pd
from config import EXCEL_PATH

def _ensure_output_directory():
    output_directory = os.path.dirname(EXCEL_PATH)
    if output_directory:
        os.makedirs(output_directory, exist_ok=True)


def _save_to_excel(id_number, ocr_text):
    _ensure_output_directory()

    record = pd.DataFrame([
        {
            "ID Number": id_number,
            "OCR Text": ocr_text,
        }
    ])

    if os.path.exists(EXCEL_PATH):
        existing = pd.read_excel(EXCEL_PATH)
        record = pd.concat([existing, record], ignore_index=True)

    record.to_excel(EXCEL_PATH, index=False)


def main():
    image_path: str | None = None

    try:
        image_path = capture_image()
        if not image_path:
            print("No image captured")
            return 1

        processed = preprocess_image(image_path)
        text = extract_text(processed)
        id_number = extract_id_number(text)

        if id_number:
            print(f"ID Number: {id_number}")
            _save_to_excel(id_number, text)
            print(f"Saved to {EXCEL_PATH}")
            return 0
        else:
            print("No ID number found")
            return 2

    except (FileNotFoundError, ValueError, RuntimeError) as error:
        print(f"Error: {error}")
        return 3

    except Exception as error:
        print(f"Unexpected error: {error}")
        return 4

    finally:
        if image_path:
            delete_file(image_path)
            print("Temporary image deleted")

if __name__ == "__main__":
    sys.exit(main())