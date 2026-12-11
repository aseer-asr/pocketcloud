"""Screen 5: Backup Folders."""
from kivy.app import App

import data
from components import (ItemCard, PrimaryButton, ScreenBase, caption, heading,
                        spacer)


class FoldersScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Backup Folders", show_back=True, **kwargs)

    def build_content(self):
        app = App.get_running_app()
        c = self.content
        c.add_widget(heading("Backup Folders"))
        c.add_widget(caption("Select which folders to protect"))
        for folder in data.FOLDERS:
            on = folder["enabled"]
            c.add_widget(ItemCard(
                folder["name"],
                "Auto-backup: %s" % ("ON" if on else "OFF"),
                right_text="ON" if on else "OFF", right_width=48,
                on_tap=lambda f=folder: app.edit_folder(f)))
        c.add_widget(spacer(4))
        c.add_widget(PrimaryButton("Add folder",
                                   on_tap=lambda: app.edit_folder(None)))
        c.add_widget(PrimaryButton("Start sync", variant="outlined",
                                   on_tap=lambda: app.go_tab("backup")))
