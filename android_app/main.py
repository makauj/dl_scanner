import os

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout

from services.export_service import export_scan_result
from services.id_parser import extract_id_number
from services.ocr_service import extract_text_from_image
from services.permissions import request_android_permissions


KV_PATH = os.path.join(os.path.dirname(__file__), "app.kv")


class RootLayout(BoxLayout):
    status_text = StringProperty("Ready")
    id_text = StringProperty("No ID scanned yet")
    captured_image = StringProperty("")
    recognized_text = StringProperty("")

    def capture_license(self):
        preview = self.ids.camera_preview
        if not preview.texture:
            self.status_text = "Camera preview is not ready yet"
            return

        output_dir = os.path.join(App.get_running_app().user_data_dir, "captures")
        os.makedirs(output_dir, exist_ok=True)
        image_path = os.path.join(output_dir, "latest_license.png")

        try:
            preview.export_to_png(image_path)
        except Exception as exc:
            self.status_text = f"Capture failed: {exc}"
            return

        self.captured_image = image_path
        self.status_text = "Running OCR..."
        self._process_capture(image_path)

    def clear_results(self):
        self.captured_image = ""
        self.recognized_text = ""
        self.id_text = "No ID scanned yet"
        self.status_text = "Ready"

    def _process_capture(self, image_path):
        try:
            text = extract_text_from_image(image_path)
            self.recognized_text = text

            id_number = extract_id_number(text)
            if not id_number:
                self.status_text = "No ID number found"
                self.id_text = "No match found"
                return

            self.id_text = id_number
            export_path = export_scan_result(id_number, text)
            self.status_text = f"Saved to {os.path.basename(export_path)}"

        except Exception as exc:
            self.status_text = f"Error: {exc}"


class LicenseScannerApp(App):
    def build(self):
        Builder.load_file(KV_PATH)
        return RootLayout()

    def on_start(self):
        request_android_permissions()


if __name__ == "__main__":
    LicenseScannerApp().run()