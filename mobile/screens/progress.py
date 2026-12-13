"""Screen 7: Backup (Progress | History) - reads the real queue (FR09)."""
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout

import theme
from components import (EmptyState, ItemCard, PrimaryButton, ScreenBase,
                        StatusProgress, heading, show_message, spacer)
from formatting import format_size, item_caption

STATUS_COLOURS = {
    "completed": theme.PRIMARY,
    "waiting": theme.TEXT_MUTED,
    "uploading": theme.PRIMARY,
    "failed": theme.ERROR,
}


class ProgressScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Backup", show_back=False, **kwargs)
        self.mode = "progress"

    def set_mode(self, mode):
        self.mode = mode
        self.refresh()

    def build_content(self):
        c = self.content
        c.add_widget(heading("Backup"))
        row = BoxLayout(size_hint_y=None, height=dp(theme.MIN_TOUCH_DP),
                        spacing=dp(theme.GAP_DP))
        for key, text in (("progress", "Progress"), ("history", "History")):
            row.add_widget(PrimaryButton(
                text, variant="filled" if self.mode == key else "grey",
                on_tap=lambda k=key: self.set_mode(k)))
        c.add_widget(row)
        if self.mode == "progress":
            self._build_progress()
        else:
            self._build_history()

    def _build_progress(self):
        db = App.get_running_app().db
        c = self.content
        summary = db.queue_summary()
        if summary["files"]:
            text = "%d files \u2022 %s pending" % (
                summary["files"], format_size(summary["pending_bytes"]))
        else:
            text = "Nothing is waiting"
        c.add_widget(ItemCard("Backup queue", text, highlight=True))

        unfinished = [r for r in db.list_items() if r["status"] != "completed"]
        if not unfinished:
            c.add_widget(EmptyState("All caught up",
                                    "Every recorded file is backed up."))
        for r in unfinished:
            if r["status"] == "uploading":
                c.add_widget(StatusProgress(r["file_name"], 0, "Uploading"))
            else:
                c.add_widget(ItemCard(
                    r["file_name"],
                    "%s \u2022 %s" % (format_size(r["size_bytes"]),
                                      r["status"].capitalize()),
                    right_text=r["status"].capitalize(), right_width=84,
                    right_color=STATUS_COLOURS[r["status"]]))

        c.add_widget(spacer(4))
        failed = db.retry_list()
        if failed:
            c.add_widget(PrimaryButton(
                "Retry failed (%d)" % len(failed), on_tap=self.retry_all))
        c.add_widget(PrimaryButton(
            "Back up now", variant="outlined",
            on_tap=lambda: show_message(
                "Not available yet",
                "Sending files to the laptop needs the laptop server, built "
                "in Assignment 4. Your files stay safely in the queue.")))

    def retry_all(self):
        db = App.get_running_app().db
        for row in db.retry_list():
            db.retry_transfer(row["id"])
        self.refresh()

    def _build_history(self):
        db = App.get_running_app().db
        items = db.list_items()
        if not items:
            self.content.add_widget(EmptyState(
                "No history yet", "Backups will be listed here."))
        for r in items:
            self.content.add_widget(ItemCard(
                r["file_name"],
                item_caption(r["size_bytes"], r["file_type"], r["status"],
                             r["backed_up_at"]),
                right_text=r["status"].capitalize(), right_width=84,
                right_color=STATUS_COLOURS[r["status"]]))
