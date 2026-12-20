"""Screen 3: My Files (real search and type filter - FR05, FR06)."""
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView

import theme
from components import (EmptyState, FormField, ItemCard, PrimaryButton,
                        ScreenBase, heading, spacer)
from formatting import format_size, item_caption

CHIPS = [(None, "All"), ("photo", "Photos"), ("video", "Videos"),
         ("music", "Music"), ("document", "Docs")]
CATEGORY_NAMES = {"photo": "Photos", "video": "Videos", "music": "Music",
                  "document": "Documents", "other": "Other"}


class FilesScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="My Files", show_back=False, **kwargs)
        self.type_filter = None

    def build_content(self):
        c = self.content
        self.type_filter = None
        c.add_widget(heading("My Files"))
        self.search = FormField("Search backups", hint="Type a file name",
                                on_text=lambda value: self.render_results())
        c.add_widget(self.search)

        self.chip_scroll = ScrollView(do_scroll_y=False, bar_width=0,
                                      size_hint_y=None,
                                      height=dp(theme.MIN_TOUCH_DP))
        self.chip_box = BoxLayout(orientation="horizontal", size_hint_x=None,
                                  spacing=dp(theme.GAP_DP))
        self.chip_box.bind(minimum_width=self.chip_box.setter("width"))
        self.chip_scroll.add_widget(self.chip_box)
        c.add_widget(self.chip_scroll)

        self.results = BoxLayout(orientation="vertical", size_hint_y=None,
                                 spacing=dp(theme.GAP_DP))
        self.results.bind(minimum_height=self.results.setter("height"))
        c.add_widget(self.results)
        c.add_widget(spacer(4))
        self.render_results()

    def set_type(self, file_type):
        self.type_filter = file_type
        self.render_results()

    def _render_chips(self):
        self.chip_box.clear_widgets()
        for key, text in CHIPS:
            self.chip_box.add_widget(PrimaryButton(
                text, size_hint_x=None, width=dp(88),
                variant="filled" if key == self.type_filter else "grey",
                on_tap=lambda k=key: self.set_type(k)))

    def render_results(self):
        app = App.get_running_app()
        db = app.db
        self._render_chips()
        self.results.clear_widgets()
        query = self.search.value

        if not db.list_items():
            self.results.add_widget(EmptyState(
                "No backup records yet",
                "Files appear here once they are recorded for backup."))
            return

        if not query and self.type_filter is None:
            for cat in db.category_summary():
                self.results.add_widget(ItemCard(
                    CATEGORY_NAMES.get(cat["file_type"], "Other"),
                    "%d items \u2022 %s" % (cat["items"],
                                            format_size(cat["total_bytes"])),
                    on_tap=lambda t=cat["file_type"]: self.set_type(t)))

        items = db.list_items(query, self.type_filter)
        for row in items:
            self.results.add_widget(ItemCard(
                row["file_name"],
                item_caption(row["size_bytes"], row["file_type"],
                             row["status"], row["backed_up_at"]),
                right_text="Details",
                on_tap=lambda i=row["id"]: app.open_item(i)))
        if not items:
            self.results.add_widget(EmptyState(
                "No files found", "Try a different name or type."))
