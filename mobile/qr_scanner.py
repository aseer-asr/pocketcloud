"""Camera QR scanning widget (Camera4Kivy + pyzbar).

QRScanView shows the camera and calls on_text(text) every time a QR code is
read. The caller (Pairing screen) decides what the text means.

If the camera libraries are missing, the app still starts; the view just
shows a clear message instead of the camera.

Verified on a Windows laptop webcam (tools/scan_spike.py). The Android part
(camera permission + CameraX provider) is NOT tested yet - that happens with
the first APK build.
"""
from kivy.clock import Clock, mainthread
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.utils import platform

import theme
from components import WrapLabel

try:
    from camera4kivy import Preview
    from PIL import Image
    from pyzbar import pyzbar
    from pyzbar.pyzbar import ZBarSymbol
    IMPORT_ERROR = None
except Exception as error:  # a library (or the zbar DLL) is missing
    Preview = None
    IMPORT_ERROR = str(error)

SCANNER_AVAILABLE = Preview is not None

if SCANNER_AVAILABLE:
    class ScanPreview(Preview):
        on_text = None

        # Called for every camera frame, NOT on the UI thread.
        def analyze_pixels_callback(self, pixels, image_size, image_pos,
                                    scale, mirror):
            image = Image.frombytes(mode="RGBA", size=image_size, data=pixels)
            codes = pyzbar.decode(image, symbols=[ZBarSymbol.QRCODE])
            if codes:
                self.report(codes[0].data.decode("utf-8", "replace"))

        @mainthread
        def report(self, text):
            if self.on_text and self.camera_connected:
                self.on_text(text)


class QRScanView(BoxLayout):
    def __init__(self, on_text, **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None,
                         height=dp(420), spacing=dp(theme.GAP_DP), **kwargs)
        self._connect_event = None
        self.preview = None
        if SCANNER_AVAILABLE:
            self.preview = ScanPreview()
            self.preview.on_text = on_text
            self.add_widget(self.preview)
        self.status = WrapLabel(text="", halign="center",
                                font_size=sp(14))
        self.add_widget(self.status)

    def set_status(self, text):
        self.status.text = text

    def start(self):
        if not SCANNER_AVAILABLE:
            self.set_status("Camera scanning is not available: %s"
                            % IMPORT_ERROR)
            return
        self.set_status("Starting the camera...")
        if platform == "android":
            self._ask_android_permission()
        else:
            self._schedule_connect()

    def stop(self):
        if self._connect_event is not None:
            self._connect_event.cancel()
            self._connect_event = None
        if self.preview is not None:
            try:
                self.preview.disconnect_camera()
            except Exception:
                pass

    # -- internals --
    def _schedule_connect(self):
        # Camera4Kivy wants the connection one time-step after the widget
        # is on screen.
        self._connect_event = Clock.schedule_once(self._connect, 0.3)

    def _connect(self, dt):
        self._connect_event = None
        options = {"enable_analyze_pixels": True}
        if platform == "android":
            options["enable_video"] = False  # safer on low-end phones
        try:
            self.preview.connect_camera(**options)
        except Exception as error:
            self.set_status("Could not start the camera: %s" % error)
            return
        self.set_status("Point the camera at the QR code on your laptop")

    def _ask_android_permission(self):
        from android.permissions import Permission, request_permissions

        def done(permissions, grants):
            Clock.schedule_once(
                lambda dt: self._after_permission(all(grants)), 0)

        request_permissions([Permission.CAMERA], done)

    def _after_permission(self, granted):
        if granted:
            self._schedule_connect()
        else:
            self.set_status("Camera permission was denied. Allow it in the "
                            "phone settings to scan the QR code.")
