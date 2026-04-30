import os
import threading
from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
from kivy.utils import platform

from services.export_service import export_scan_result
from services.id_parser import extract_id_number
from services.ocr_service import extract_text_from_image
from services.permissions import request_android_permissions

try:
    from plyer import vibrator
except Exception:
    vibrator = None

KV_PATH = os.path.join(os.path.dirname(__file__), "app.kv")


class RootLayout(BoxLayout):
    status_text = StringProperty("Ready")
    id_text = StringProperty("No ID scanned yet")
    captured_image = StringProperty("")
    recognized_text = StringProperty("")
    is_processing = BooleanProperty(False)
    auto_scan_active = BooleanProperty(False)
    flash_enabled = BooleanProperty(False)

    def __init__(self, **kwargs):
        super(RootLayout, self).__init__(**kwargs)
        self._auto_scan_event = None
        # Schedule initial camera configuration
        Clock.schedule_once(self._configure_android_camera, 2)

    def capture_license(self, is_auto=False):
        if self.is_processing:
            return

        preview = self.ids.camera_preview
        if not preview.texture:
            if not is_auto:
                self.status_text = "Camera preview is not ready yet"
            return

        self.is_processing = True
        output_dir = os.path.join(App.get_running_app().user_data_dir, "captures")
        os.makedirs(output_dir, exist_ok=True)
        image_path = os.path.join(output_dir, "latest_license.png")

        try:
            preview.export_to_png(image_path)
        except Exception as exc:
            if not is_auto:
                self.status_text = f"Capture failed: {exc}"
            self.is_processing = False
            return

        self.captured_image = image_path
        if not is_auto:
            self.status_text = "Running OCR..."
        self._process_capture(image_path, is_auto)

    def toggle_auto_scan(self, state):
        if state == 'down':
            self.auto_scan_active = True
            self.status_text = "Auto-scanning active..."
            self._auto_scan_event = Clock.schedule_interval(
                lambda dt: self.capture_license(is_auto=True), 2.5
            )
        else:
            self.auto_scan_active = False
            if self._auto_scan_event:
                Clock.unschedule(self._auto_scan_event)
            self.status_text = "Ready"

    def toggle_flash(self):
        self.flash_enabled = not self.flash_enabled
        self._configure_android_camera()
        if platform != 'android':
            self.status_text = "Flash only supported on Android"

    def _configure_android_camera(self, dt=0):
        if platform != 'android':
            return
            
        try:
            from jnius import autoclass
            camera_widget = self.ids.camera_preview
            # Kivy's CameraAndroid uses a _camera attribute for the android.hardware.Camera instance
            if hasattr(camera_widget, '_camera'):
                android_camera = camera_widget._camera
                if android_camera:
                    params = android_camera.getParameters()
                    
                    # Set Flash
                    flash_mode = "torch" if self.flash_enabled else "off"
                    params.setFlashMode(flash_mode)
                    
                    # Set Continuous Auto-Focus if supported
                    supported_focus_modes = params.getSupportedFocusModes().toArray()
                    if "continuous-picture" in supported_focus_modes:
                        params.setFocusMode("continuous-picture")
                    elif "continuous-video" in supported_focus_modes:
                        params.setFocusMode("continuous-video")
                    
                    android_camera.setParameters(params)
        except Exception as e:
            print(f"Camera config error: {e}")

    def clear_results(self):
        self.captured_image = ""
        self.recognized_text = ""
        self.id_text = "No ID scanned yet"
        self.status_text = "Ready"
        self.is_processing = False

    def _vibrate(self):
        if vibrator:
            try:
                vibrator.vibrate(0.1)
            except:
                pass

    def _process_capture(self, image_path, is_auto):
        def run_ocr():
            try:
                text = extract_text_from_image(image_path)
                id_number = extract_id_number(text)

                def update_ui(dt):
                    self.is_processing = False
                    self.recognized_text = text
                    if id_number:
                        self.id_text = id_number
                        self._vibrate()
                        export_path = export_scan_result(id_number, text)
                        self.status_text = f"Found! Saved to {os.path.basename(export_path)}"
                    else:
                        if not is_auto:
                            self.status_text = "No ID number found"
                            self.id_text = "No match found"
                        elif self.auto_scan_active:
                            self.status_text = "Auto-scanning..."

                Clock.schedule_once(update_ui)

            except Exception as exc:
                def on_error(dt):
                    self.is_processing = False
                    if not is_auto:
                        self.status_text = f"Error: {exc}"
                Clock.schedule_once(on_error)

        threading.Thread(target=run_ocr, daemon=True).start()


class LicenseScannerApp(App):
    def build(self):
        Builder.load_file(KV_PATH)
        return RootLayout()

    def on_start(self):
        request_android_permissions()


if __name__ == "__main__":
    LicenseScannerApp().run()
