"""PocketCloud - app entry point.

Run from the project root with:  python mobile/main.py
Phase 3 skeleton: it only shows a placeholder screen.
The 8 real screens are added in Phase 4.
"""
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.label import Label
from kivy.utils import platform

import theme

# On a computer, use a phone-sized window for testing. Android ignores this.
if platform != "android":
    Window.size = (360, 640)

Window.clearcolor = theme.hex_to_rgba(theme.BACKGROUND_ALT)


class PocketCloudApp(App):
    title = "PocketCloud"

    def build(self):
        return Label(
            text="PocketCloud\n(project skeleton)",
            font_size=theme.FONT_HEADER_SP * 2,
            halign="center",
            color=theme.hex_to_rgba(theme.TEXT),
        )


if __name__ == "__main__":
    PocketCloudApp().run()
