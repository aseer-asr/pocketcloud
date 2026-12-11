"""Screen 6: Add / Edit Folder (form with validation)."""
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.metrics import dp

import data
import theme
import validators
from components import (FormField, PrimaryButton, ScreenBase, heading,
                        spacer)


class FolderFormScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Add Folder", show_back=True, **kwargs)
        self.auto_on = True

    def build_content(self):
        app = App.get_running_app()
        self.folder = app.editing_folder
        editing = self.folder is not None
        self.appbar.set_title("Edit Folder" if editing else "Add Folder")
        self.auto_on = self.folder["enabled"] if editing else True

        c = self.content
        c.add_widget(heading("Add / Edit Folder"))
        self.name_field = FormField(
            "Backup name", hint="For example: Lectures",
            text=self.folder["name"] if editing else "")
        self.path_field = FormField(
            "Folder path on phone", hint="/Documents/Lectures",
            text=self.folder["path"] if editing else "")
        c.add_widget(self.name_field)
        c.add_widget(self.path_field)
        self.toggle = PrimaryButton(self._toggle_text(), variant="grey",
                                    on_tap=self.toggle_auto)
        c.add_widget(self.toggle)
        c.add_widget(spacer(4))
        c.add_widget(PrimaryButton("Save", on_tap=self.save))
        c.add_widget(PrimaryButton("Cancel", variant="outlined",
                                   on_tap=app.back))

    def _toggle_text(self):
        return "Auto-backup: %s" % ("ON" if self.auto_on else "OFF")

    def toggle_auto(self):
        self.auto_on = not self.auto_on
        self.toggle.label.text = self._toggle_text().upper()

    def save(self):
        name_error = validators.validate_folder_name(self.name_field.value)
        path_error = validators.validate_folder_path(self.path_field.value)
        self.name_field.set_error(name_error)
        self.path_field.set_error(path_error)
        if name_error or path_error:
            return
        data.save_folder(self.folder, self.name_field.value,
                         self.path_field.value, self.auto_on)
        App.get_running_app().back()
