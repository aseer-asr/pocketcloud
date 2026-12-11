"""Screen 8: Settings."""
from kivy.app import App

import data
from components import ItemCard, ScreenBase, heading, show_message


class SettingsScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Settings", show_back=False, **kwargs)

    def build_content(self):
        app = App.get_running_app()
        c = self.content
        c.add_widget(heading("Settings"))
        for item in data.SETTINGS:
            c.add_widget(ItemCard(
                item["title"], item["caption"],
                on_tap=lambda: show_message(
                    "Demo mode",
                    "Settings are not saved yet. They become real in Assignment 3.")))
        c.add_widget(ItemCard("Re-pair laptop", "Opens Device Pairing",
                              on_tap=lambda: app.push("pairing")))
