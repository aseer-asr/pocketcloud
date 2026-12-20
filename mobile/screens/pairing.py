"""Screen 1: Device Pairing - real QR scan (FR08)."""
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.label import Label

import pairing_data
import theme
import validators
from components import (FormField, PrimaryButton, RoundedBox, ScreenBase,
                        caption, heading, show_message, spacer)
from qr_scanner import QRScanView
from theme import hex_to_rgba as rgba


class PairingScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Pair Laptop", show_back=False, **kwargs)
        self.scan_view = None
        self._done = False

    def on_pre_enter(self, *args):
        # Back arrow only when opened again from Settings (not on first run).
        self.appbar.set_back(bool(App.get_running_app().stack))
        self.stop_scan()
        super().on_pre_enter(*args)

    def on_leave(self, *args):
        self.stop_scan()

    def build_content(self):
        c = self.content
        c.add_widget(heading("Pair Laptop"))
        c.add_widget(caption("Scan the QR code shown by the PocketCloud server."))

        anchor = AnchorLayout(size_hint_y=None, height=dp(200))
        box = RoundedBox(bg=theme.WHITE, border=theme.SECONDARY,
                         size_hint=(None, None), size=(dp(180), dp(180)))
        box.add_widget(Label(
            text="Your laptop shows the\nQR code here:\npython server/pairing_qr.py",
            halign="center", font_size=dp(12),
            color=rgba(theme.TEXT_MUTED)))
        anchor.add_widget(box)
        c.add_widget(anchor)

        c.add_widget(PrimaryButton("Scan QR code", on_tap=self.start_scan))
        c.add_widget(caption("Or enter the code manually", halign="center"))

        self.code_field = FormField("Pairing code", hint="6-digit code",
                                    input_filter="int")
        c.add_widget(self.code_field)
        c.add_widget(PrimaryButton("Pair with code", variant="outlined",
                                   on_tap=self.pair_with_code))
        c.add_widget(spacer(8))

    # ---- QR scanning ----
    def start_scan(self):
        self._done = False
        c = self.content
        c.clear_widgets()
        c.add_widget(heading("Scan QR code"))
        c.add_widget(caption("Point the camera at the QR code on your laptop."))
        self.scan_view = QRScanView(on_text=self.on_scanned)
        c.add_widget(self.scan_view)
        c.add_widget(PrimaryButton("Cancel", variant="outlined",
                                   on_tap=self.cancel_scan))
        self.scan_view.start()

    def stop_scan(self):
        if self.scan_view is not None:
            self.scan_view.stop()
            self.scan_view = None

    def cancel_scan(self):
        self.stop_scan()
        self.refresh()

    def on_scanned(self, text):
        if self._done or self.scan_view is None:
            return
        app = App.get_running_app()
        ok, message = pairing_data.handle_scanned_text(app.db, text)
        self.scan_view.set_status(message)
        if ok:
            self._done = True
            self.stop_scan()
            show_message("Paired", message, on_close=app.finish_pairing)

    # ---- manual code (needs the laptop server, so not available yet) ----
    def pair_with_code(self):
        error = validators.validate_pairing_code(self.code_field.value)
        self.code_field.set_error(error)
        if error is None:
            show_message(
                "Not available yet",
                "Pairing with a typed code needs the laptop server, which is "
                "built in Assignment 4. Please use SCAN QR CODE.")
