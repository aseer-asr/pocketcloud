"""Screen 1: Device Pairing (start screen)."""
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.label import Label

import theme
import validators
from components import (FormField, PrimaryButton, RoundedBox, ScreenBase,
                        caption, heading, show_message, spacer)
from theme import hex_to_rgba as rgba


class PairingScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Pair Laptop", show_back=False, **kwargs)

    def on_pre_enter(self, *args):
        # Back arrow only when opened again from Settings (not on first run).
        self.appbar.set_back(bool(App.get_running_app().stack))
        super().on_pre_enter(*args)

    def build_content(self):
        c = self.content
        c.add_widget(heading("Pair Laptop"))
        c.add_widget(caption("Scan the QR code shown by the PocketCloud server."))

        anchor = AnchorLayout(size_hint_y=None, height=dp(200))
        box = RoundedBox(bg=theme.WHITE, border=theme.SECONDARY,
                         size_hint=(None, None), size=(dp(180), dp(180)))
        box.add_widget(Label(text="QR SCAN AREA\n(MOCKUP)", halign="center",
                             color=rgba(theme.TEXT_MUTED)))
        anchor.add_widget(box)
        c.add_widget(anchor)

        c.add_widget(PrimaryButton("Scan QR code", on_tap=self.scan_qr))
        c.add_widget(caption("Or enter the code manually", halign="center"))

        self.code_field = FormField("Pairing code", hint="6-digit code",
                                    input_filter="int")
        c.add_widget(self.code_field)
        c.add_widget(PrimaryButton("Pair with code", variant="outlined",
                                   on_tap=self.pair_with_code))
        c.add_widget(spacer(8))

    def scan_qr(self):
        # Assignment 2 is UI only: the camera scan is simulated.
        # Real QR camera scanning (FR08) is built in Assignment 3.
        show_message(
            "Demo mode",
            "QR scanning is simulated in this version. The real camera "
            "scan will be added in Assignment 3.",
            on_close=App.get_running_app().finish_pairing)

    def pair_with_code(self):
        error = validators.validate_pairing_code(self.code_field.value)
        self.code_field.set_error(error)
        if error is None:
            App.get_running_app().finish_pairing()
