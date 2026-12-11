"""Screen 2: Dashboard."""
from kivy.app import App

import data
from components import ItemCard, ScreenBase, heading, section_title, spacer


class DashboardScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="PocketCloud", show_back=False, **kwargs)

    def build_content(self):
        app = App.get_running_app()
        c = self.content
        laptop = data.LAPTOP
        c.add_widget(heading(data.greeting()))
        state = "Connected" if laptop["connected"] else "Not reachable"
        c.add_widget(ItemCard(
            "Laptop: %s" % state,
            "%s \u2022 %s" % (laptop["network"], laptop["note"]),
            highlight=True))
        c.add_widget(ItemCard(
            "Backup status",
            "Queue: %d files \u2022 %d MB pending" % (
                data.QUEUE["files"], data.QUEUE["pending_mb"])))
        c.add_widget(spacer(4))
        c.add_widget(section_title("Quick actions"))
        c.add_widget(ItemCard("Back up now", "Start selected folders",
                              on_tap=lambda: app.go_tab("backup")))
        c.add_widget(ItemCard("Choose folders", "Select what to protect",
                              on_tap=lambda: app.push("folders")))
        c.add_widget(ItemCard("Browse backed-up files",
                              "Photos, videos and documents",
                              on_tap=lambda: app.go_tab("files")))
