"""EXPERIMENT (not part of the app): can this laptop read a PocketCloud QR?

Two modes, run from the project root with the virtual environment active.

1) Picture mode - no camera needed, tests the QR-reading library only:
       python tools/scan_spike.py --image server_data/pairing_qr.png

2) Camera mode - opens the laptop webcam; show the QR (for example on your
   phone screen) to the camera:
       python tools/scan_spike.py

The secret token is never printed or shown on screen.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "mobile"))

import pairing_data  # noqa: E402


def describe(text):
    """Returns (is_valid, message) for scanned text. Never shows the token."""
    try:
        info = pairing_data.parse_pairing_payload(text)
    except pairing_data.PairingError as error:
        return False, "Not accepted: %s" % error
    return True, "VALID PocketCloud code: %s at %s:%d" % (
        info["name"], info["host"], info["port"])


def decode_texts(pil_image):
    from pyzbar import pyzbar
    from pyzbar.pyzbar import ZBarSymbol
    codes = pyzbar.decode(pil_image, symbols=[ZBarSymbol.QRCODE])
    return [c.data.decode("utf-8", "replace") for c in codes]


def run_image_mode(path):
    from PIL import Image
    texts = decode_texts(Image.open(path))
    if not texts:
        print("No QR code found in this picture.")
        return 1
    for text in texts:
        print(describe(text)[1])
    return 0


def run_camera_mode():
    from camera4kivy import Preview
    from kivy.app import App
    from kivy.clock import mainthread
    from kivy.core.window import Window
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.label import Label
    from PIL import Image

    Window.size = (360, 640)

    class ScanPreview(Preview):
        on_text = None

        # Runs for every camera frame, NOT on the UI thread.
        def analyze_pixels_callback(self, pixels, image_size, image_pos,
                                    scale, mirror):
            image = Image.frombytes(mode="RGBA", size=image_size, data=pixels)
            texts = decode_texts(image)
            if texts:
                self.report(texts[0])

        @mainthread
        def report(self, text):
            if self.on_text:
                self.on_text(text)

    class SpikeApp(App):
        def build(self):
            root = BoxLayout(orientation="vertical")
            self.preview = ScanPreview()
            self.preview.on_text = self.show
            self.status = Label(
                text="Show the PocketCloud QR to the camera",
                size_hint_y=None, height=120, halign="center")
            self.status.bind(size=self.status.setter("text_size"))
            root.add_widget(self.preview)
            root.add_widget(self.status)
            return root

        def on_start(self):
            self.preview.connect_camera(enable_analyze_pixels=True)

        def on_stop(self):
            self.preview.disconnect_camera()

        def show(self, text):
            ok, message = describe(text)
            self.status.text = message
            print(message)

    SpikeApp().run()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", help="read the QR from a picture file")
    args = parser.parse_args()
    if args.image:
        sys.exit(run_image_mode(args.image))
    run_camera_mode()
