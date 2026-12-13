"""Screen 4: File Details (reads the real database)."""
from kivy.app import App

from components import (EmptyState, ItemCard, PrimaryButton, ScreenBase,
                        caption, confirm, heading, show_message, spacer)
from formatting import format_date, format_size, type_label

DEMO_TEXT = ("Restoring, renaming and deleting laptop files need the laptop "
             "server. They are built in Assignment 4.")


class DetailsScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="File Details", show_back=True, **kwargs)

    def build_content(self):
        app = App.get_running_app()
        item = (app.db.get_item(app.selected_item_id)
                if app.selected_item_id else None)
        c = self.content
        c.add_widget(heading("File Details"))
        if item is None:
            c.add_widget(EmptyState("File not found",
                                    "It may have been removed."))
            return
        when = (format_date(item["backed_up_at"])
                if item["backed_up_at"] else "not backed up yet")
        c.add_widget(ItemCard("FILE PREVIEW", item["file_name"],
                              highlight=True, min_height=140))
        c.add_widget(ItemCard(
            "Name: %s" % item["file_name"],
            "Size: %s \u2022 Type: %s" % (format_size(item["size_bytes"]),
                                          type_label(item["file_type"]))))
        c.add_widget(ItemCard(
            "Status: %s" % item["status"].capitalize(),
            "Backed up: %s" % when))
        c.add_widget(spacer(4))
        c.add_widget(PrimaryButton(
            "Download / Restore",
            on_tap=lambda: show_message("Not available yet", DEMO_TEXT)))
        c.add_widget(PrimaryButton(
            "Rename / Move", variant="outlined",
            on_tap=lambda: show_message("Not available yet", DEMO_TEXT)))
        c.add_widget(PrimaryButton(
            "Delete backup", variant="outlined", on_tap=self.ask_delete))
        c.add_widget(caption(
            "Deleting a phone file never deletes the laptop copy."))

    def ask_delete(self):
        confirm(
            "Delete backup?",
            "This would remove only the backup copy on the laptop. "
            "Your phone file is not touched.",
            on_yes=lambda: show_message(
                "Not available yet", "Nothing was deleted. " + DEMO_TEXT))
