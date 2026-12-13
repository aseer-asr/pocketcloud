"""Screen 5: Backup Folders (real database - FR01, FR02)."""
from kivy.app import App

from components import (EmptyState, ItemCard, PrimaryButton, ScreenBase,
                        caption, heading, spacer)


class FoldersScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Backup Folders", show_back=True, **kwargs)

    def build_content(self):
        app = App.get_running_app()
        c = self.content
        c.add_widget(heading("Backup Folders"))
        c.add_widget(caption("Select which folders to protect"))
        folders = app.db.list_folders()
        if not folders:
            c.add_widget(EmptyState(
                "No folders yet",
                "Tap ADD FOLDER to choose a folder to back up."))
        for folder in folders:
            on = bool(folder["enabled"])
            c.add_widget(ItemCard(
                folder["name"],
                "%s \u2022 Auto-backup: %s" % (folder["path"],
                                               "ON" if on else "OFF"),
                right_text="ON" if on else "OFF", right_width=48,
                on_tap=lambda i=folder["id"]: app.edit_folder(i)))
        c.add_widget(spacer(4))
        c.add_widget(PrimaryButton("Add folder",
                                   on_tap=lambda: app.edit_folder(None)))
        c.add_widget(PrimaryButton("Start sync", variant="outlined",
                                   on_tap=lambda: app.go_tab("backup")))
