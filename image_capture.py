import cv2
from google.cloud import vision
import pytesseract
import pandas as pd
import re
import os
import dotenv

# --- CONFIG ---
dotenv.load_dotenv()
credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
if credentials_path:
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = credentials_path

# --- STEP 1: CAPTURE IMAGE ---
def capture_image():
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Camera not accessible")
        return None

    print("Press SPACE to capture")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.imshow("Scan License", frame)
        key = cv2.waitKey(1)

        if key == 32:  # SPACE
            cv2.imwrite("license.jpg", frame)
            cap.release()
            cv2.destroyAllWindows()
            return "license.jpg"

        elif key == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
    return None


# --- STEP 2: SEND TO GOOGLE VISION ---
def extract_text(image_path):
    client = vision.ImageAnnotatorClient()

    with open(image_path, "rb") as f:
        content = f.read()

    image = vision.Image(content=content)
    response = client.text_detection(image=image)

    texts = response.text_annotations
    return texts[0].description if texts else ""


# --- STEP 3: PARSE DATA ---
def parse_license(text):
    data = {}

    # Basic patterns (you will refine these)
    id = re.search(r'ID[:\s]*(\w+)', text)
    name = re.search(r'Name[:\s]+([A-Z\s]+)', text)
    dob = re.search(r'(\d{2}/\d{2}/\d{4})', text)
    dl = re.search(r'(DL\s*No[:\s]*\w+)', text)
    
    data["ID"] = id.group(1) if id else None
    data["Name"] = name.group(1).strip() if name else None
    data["DOB"] = dob.group(1) if dob else None
    data["DL Number"] = dl.group(1) if dl else None

    return data


# --- STEP 4: EXPORT TO EXCEL ---
def save_to_excel(data):
    df = pd.DataFrame([data])
    if os.path.exists("output.xlsx"):
        existing_df = pd.read_excel("output.xlsx")
        df = pd.concat([existing_df, df], ignore_index=True)
    df.to_excel("output.xlsx", index=False)
    print("Saved to output.xlsx")

def delete_image(image_path):
    if os.path.exists(image_path):
        os.remove(image_path)
        print(f"Deleted {image_path}")


# --- MAIN FLOW ---
image_path = capture_image()

if image_path:
    text = extract_text(image_path)
    print("OCR TEXT:\n", text)

    parsed = parse_license(text)
    print("PARSED DATA:\n", parsed)

    save_to_excel(parsed)
    delete_image(image_path)
else:
    print("No image captured")