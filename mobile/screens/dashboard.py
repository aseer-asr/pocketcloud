"""Screen 2: Dashboard (reads the real database)."""
from kivy.app import App

import data
from components import ItemCard, ScreenBase, heading, section_title, spacer
from formatting import format_size


class DashboardScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="PocketCloud", show_back=False, **kwargs)

    def build_content(self):
        app = App.get_running_app()
        db = app.db
        c = self.content
        c.add_widget(heading(data.greeting()))

        device = db.get_device()
        if device:
            c.add_widget(ItemCard(
                "Laptop: Paired",
                "%s \u2022 %s:%d" % (device["name"], device["host"],
                                     device["port"]),
                highlight=True))
        else:
            c.add_widget(ItemCard(
                "Laptop: Not paired",
                "Open Settings > Re-pair laptop to scan the QR code"))

        summary = db.queue_summary()
        if summary["files"]:
            text = "Queue: %d files \u2022 %s pending" % (
                summary["files"], format_size(summary["pending_bytes"]))
        else:
            text = "Queue is empty"
        c.add_widget(ItemCard("Backup status", text))

        c.add_widget(spacer(4))
        c.add_widget(section_title("Quick actions"))
        c.add_widget(ItemCard("Back up now", "Start selected folders",
                              on_tap=lambda: app.go_tab("backup")))
        c.add_widget(ItemCard("Choose folders", "Select what to protect",
                              on_tap=lambda: app.push("folders")))
        c.add_widget(ItemCard("Browse backed-up files",
                              "Photos, videos and documents",
                              on_tap=lambda: app.go_tab("files")))
