"""Screen 7: Backup (Progress | History)."""
from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout

import data
import theme
from components import (ItemCard, PrimaryButton, ScreenBase, StatusProgress,
                        heading, spacer)

HISTORY_COLOURS = {
    "Completed": theme.PRIMARY,
    "Waiting": theme.TEXT_MUTED,
    "Failed": theme.ERROR,
}


class ProgressScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Backup", show_back=False, **kwargs)
        self.mode = "progress"
        self.paused = False
        self.bars = []
        self._timer = None

    def on_enter(self, *args):
        # Fake progress so the demo looks alive (no real transfer yet).
        self._timer = Clock.schedule_interval(self._tick, 0.6)

    def on_leave(self, *args):
        if self._timer:
            self._timer.cancel()
            self._timer = None

    def _tick(self, dt):
        data.advance_progress(data.PROGRESS_ITEMS, paused=self.paused)
        if self.mode == "progress":
            for bar, item in zip(self.bars, data.PROGRESS_ITEMS):
                bar.set_progress(item["percent"], item["status"])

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
        c = self.content
        c.add_widget(ItemCard(
            "Laptop connected",
            "%d files waiting \u2022 Wi-Fi" % data.QUEUE["files"],
            highlight=True))
        self.bars = []
        for item in data.PROGRESS_ITEMS:
            bar = StatusProgress(item["name"], item["percent"], item["status"])
            self.bars.append(bar)
            c.add_widget(bar)
        c.add_widget(spacer(4))
        self.pause_button = PrimaryButton(
            "Resume backup" if self.paused else "Pause backup",
            variant="outlined", on_tap=self.toggle_pause)
        c.add_widget(self.pause_button)

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_button.label.text = (
            "RESUME BACKUP" if self.paused else "PAUSE BACKUP")

    def _build_history(self):
        for entry in data.HISTORY:
            self.content.add_widget(ItemCard(
                entry["name"], entry["detail"],
                right_text=entry["status"], right_width=84,
                right_color=HISTORY_COLOURS[entry["status"]]))
