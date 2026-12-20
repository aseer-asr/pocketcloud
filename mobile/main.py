"""PocketCloud - app entry point and navigation.

Run from the project root with:  python mobile/main.py

Navigation rules (Assignment 2):
  * The app starts on Device Pairing; a successful pair opens Dashboard and
    clears the back stack.
  * Bottom tabs (Home, Files, Backup, Settings) start a new back stack.
  * Detail screens are opened with push() and closed with back()
    (AppBar arrow or the Android back key).
"""
import os

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import NoTransition, ScreenManager
from kivy.utils import platform

import theme
from components import BottomNav
from db import Database
from screens.dashboard import DashboardScreen
from screens.details import DetailsScreen
from screens.files import FilesScreen
from screens.folder_form import FolderFormScreen
from screens.folders import FoldersScreen
from screens.pairing import PairingScreen
from screens.progress import ProgressScreen
from screens.settings import SettingsScreen

# On a computer, use a phone-sized window for testing. Android ignores this.
if platform != "android":
    Window.size = (360, 640)
Window.clearcolor = theme.hex_to_rgba(theme.BACKGROUND_ALT)

TAB_SCREENS = {"home": "dashboard", "files": "files",
               "backup": "backup", "settings": "settings"}
# Which bottom tab is highlighted for each screen (None = nav bar hidden).
TAB_FOR_SCREEN = {
    "pairing": None, "dashboard": "home", "files": "files",
    "details": "files", "folders": "backup", "folder_form": "backup",
    "backup": "backup", "settings": "settings",
}


class PocketCloudApp(App):
    title = "PocketCloud"

    def build(self):
        self.stack = []
        self.selected_item_id = None
        self.editing_folder_id = None

        # The database file lives in the app's private data folder.
        self.db = Database(os.path.join(self.user_data_dir, "pocketcloud.db"))
        self.db.recover_interrupted()  # NFR04: half-done uploads become failed

        root = BoxLayout(orientation="vertical")
        self.sm = ScreenManager(transition=NoTransition())
        for screen in (
            PairingScreen(name="pairing"),
            DashboardScreen(name="dashboard"),
            FilesScreen(name="files"),
            DetailsScreen(name="details"),
            FoldersScreen(name="folders"),
            FolderFormScreen(name="folder_form"),
            ProgressScreen(name="backup"),
            SettingsScreen(name="settings"),
        ):
            self.sm.add_widget(screen)
        self.bottom_nav = BottomNav(on_select=self.switch_tab)
        root.add_widget(self.sm)
        root.add_widget(self.bottom_nav)

        self.sm.bind(current=self._on_screen_change)
        # First run: pairing. Later runs: straight to the Dashboard.
        start = "dashboard" if self.db.get_device() else "pairing"
        self.sm.current = start
        self._on_screen_change(self.sm, start)
        Window.bind(on_keyboard=self._on_keyboard)
        return root

    # ---- navigation ----
    def _on_screen_change(self, sm, name):
        tab = TAB_FOR_SCREEN.get(name)
        self.bottom_nav.show(tab is not None)
        self.bottom_nav.set_active(tab)

    def switch_tab(self, tab_key):
        self.go_tab(TAB_SCREENS[tab_key])

    def go_tab(self, screen_name):
        self.stack = []
        self.sm.current = screen_name

    def push(self, screen_name):
        self.stack.append(self.sm.current)
        self.sm.current = screen_name

    def back(self):
        """Go to the previous screen. Returns True if the key was handled."""
        if self.stack:
            self.sm.current = self.stack.pop()
            return True
        return False

    def finish_pairing(self):
        self.stack = []
        self.sm.current = "dashboard"

    def open_item(self, item_id):
        self.selected_item_id = item_id
        self.push("details")

    def edit_folder(self, folder_id):
        """folder_id=None means 'add a new folder'."""
        self.editing_folder_id = folder_id
        self.push("folder_form")

    def on_stop(self):
        self.sm.get_screen("pairing").stop_scan()  # release the camera
        self.db.close()

    def _on_keyboard(self, window, key, *args):
        if key == 27:  # Esc on computer, Back key on Android
            return self.back()
        return False


if __name__ == "__main__":
    PocketCloudApp().run()
