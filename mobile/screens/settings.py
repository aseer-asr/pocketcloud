"""Screen 8: Settings (+ Developer tools for testing)."""
from kivy.app import App

import data
import sample_data
from components import (ItemCard, ScreenBase, confirm, heading,
                        section_title, show_message, spacer)


class SettingsScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Settings", show_back=False, **kwargs)

    def build_content(self):
        app = App.get_running_app()
        c = self.content
        c.add_widget(heading("Settings"))
        device = app.db.get_device()
        for item in data.SETTINGS:
            if item["title"] == "Storage device":
                text = ("%s \u2022 %s:%d" % (device["name"], device["host"],
                                             device["port"])
                        if device else "Not paired")
                c.add_widget(ItemCard(item["title"], text))
                continue
            c.add_widget(ItemCard(
                item["title"], item["caption"],
                on_tap=lambda: show_message(
                    "Not available yet",
                    "These preferences are not saved yet. They are added "
                    "in a later step.")))
        c.add_widget(ItemCard("Re-pair laptop", "Opens Device Pairing",
                              on_tap=lambda: app.push("pairing")))

        c.add_widget(spacer(8))
        c.add_widget(section_title("Developer tools (for testing)"))
        c.add_widget(ItemCard(
            "Load sample data", "Adds real test rows to the database",
            on_tap=self.load_samples))
        c.add_widget(ItemCard(
            "Simulate a failed transfer", "Moves one waiting file to Retry",
            on_tap=self.simulate_fail))
        c.add_widget(ItemCard(
            "Clear all app data", "Empties every table",
            on_tap=self.ask_clear))
        c.add_widget(ItemCard(
            "Database file", app.db.path))

    def load_samples(self):
        db = App.get_running_app().db
        count = sample_data.load_sample_data(db)
        show_message("Sample data",
                     "Added %d sample files." % count if count else
                     "Skipped: the database already has files.")

    def simulate_fail(self):
        db = App.get_running_app().db
        name = sample_data.simulate_failure(db)
        show_message("Simulated failure",
                     "%s moved to the retry list." % name if name else
                     "No waiting file to fail.")

    def ask_clear(self):
        confirm("Clear all data?",
                "Folders, files, queue and paired device in the app "
                "database will be deleted. Nothing on your laptop changes.",
                on_yes=self.clear_all, yes_text="Clear")

    def clear_all(self):
        App.get_running_app().db.clear_all_data()
        show_message("Done", "All app data was cleared.")
