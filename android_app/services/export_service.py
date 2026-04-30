import os
from datetime import datetime

from kivy.app import App
from openpyxl import Workbook, load_workbook


def export_scan_result(id_number, ocr_text):
    app = App.get_running_app()
    export_dir = os.path.join(app.user_data_dir, "exports") if app else os.path.join(os.getcwd(), "exports")
    os.makedirs(export_dir, exist_ok=True)

    export_path = os.path.join(export_dir, "license_scans.xlsx")
    row = [datetime.now().isoformat(timespec="seconds"), id_number, ocr_text]

    if os.path.exists(export_path):
        workbook = load_workbook(export_path)
        sheet = workbook.active
    else:
        workbook = Workbook()
        sheet = workbook.active
        sheet.append(["Timestamp", "ID Number", "OCR Text"])

    sheet.append(row)
    workbook.save(export_path)

    return export_path
