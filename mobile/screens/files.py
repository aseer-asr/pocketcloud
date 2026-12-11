"""Screen 3: My Files (search + empty state)."""
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.metrics import dp

import data
import theme
from components import (EmptyState, FormField, ItemCard, ScreenBase, heading,
                        show_message, spacer)


class FilesScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="My Files", show_back=False, **kwargs)

    def build_content(self):
        c = self.content
        c.add_widget(heading("My Files"))
        self.search = FormField("Search backups", hint="Type a file name",
                                on_text=self.render_results)
        c.add_widget(self.search)
        self.results = BoxLayout(orientation="vertical", size_hint_y=None,
                                 spacing=dp(theme.GAP_DP))
        self.results.bind(minimum_height=self.results.setter("height"))
        c.add_widget(self.results)
        c.add_widget(spacer(4))
        self.render_results("")

    def render_results(self, query):
        app = App.get_running_app()
        self.results.clear_widgets()
        query = (query or "").strip()
        if not query:
            for cat in data.CATEGORIES:
                self.results.add_widget(ItemCard(
                    cat["name"],
                    "%d items \u2022 %s" % (cat["items"], cat["size"]),
                    on_tap=lambda: show_message(
                        "Demo mode",
                        "Category browsing will use real data in Assignment 3.")))
        matches = data.search_files(query)
        for f in matches:
            self.results.add_widget(ItemCard(
                f["name"],
                "%s \u2022 %s \u2022 %s" % (f["size"], f["type"], f["backed_up"]),
                right_text="Details",
                on_tap=lambda f=f: app.open_file(f)))
        if not matches:
            self.results.add_widget(EmptyState(
                "No files found", "Try a different file name."))
