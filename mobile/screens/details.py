"""Screen 4: File Details."""
from kivy.app import App

import data
from components import (ItemCard, PrimaryButton, ScreenBase, caption, confirm,
                        heading, show_message, spacer)

DEMO_TEXT = "This action is a demo in Assignment 2. It will work in Assignment 4."


class DetailsScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="File Details", show_back=True, **kwargs)

    def build_content(self):
        app = App.get_running_app()
        f = app.selected_file or data.FILES[0]
        c = self.content
        c.add_widget(heading("File Details"))
        c.add_widget(ItemCard("FILE PREVIEW", f["name"], highlight=True,
                              min_height=140))
        c.add_widget(ItemCard("Name: %s" % f["name"],
                              "Size: %s \u2022 Backed up: %s" % (
                                  f["size"], f["backed_up"])))
        c.add_widget(spacer(4))
        c.add_widget(PrimaryButton(
            "Download / Restore",
            on_tap=lambda: show_message("Demo mode", DEMO_TEXT)))
        c.add_widget(PrimaryButton(
            "Rename / Move", variant="outlined",
            on_tap=lambda: show_message("Demo mode", DEMO_TEXT)))
        c.add_widget(PrimaryButton(
            "Delete backup", variant="outlined", on_tap=self.ask_delete))
        c.add_widget(caption("Deleting a phone file never deletes the laptop copy."))

    def ask_delete(self):
        confirm(
            "Delete backup?",
            "This removes only the backup copy on the laptop. "
            "Your phone file is not touched.",
            on_yes=lambda: show_message(
                "Demo mode", "Nothing was deleted. " + DEMO_TEXT))
