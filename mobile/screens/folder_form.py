"""Screen 6: Add / Edit Folder (saves to the database - FR01, FR03, FR04)."""
from kivy.app import App

import validators
from components import (FormField, PrimaryButton, ScreenBase, confirm,
                        heading, spacer)


class FolderFormScreen(ScreenBase):
    def __init__(self, **kwargs):
        super().__init__(title="Add Folder", show_back=True, **kwargs)
        self.auto_on = True
        self.folder_id = None

    def build_content(self):
        app = App.get_running_app()
        folder = (app.db.get_folder(app.editing_folder_id)
                  if app.editing_folder_id else None)
        self.folder_id = folder["id"] if folder else None
        editing = folder is not None
        self.appbar.set_title("Edit Folder" if editing else "Add Folder")
        self.auto_on = bool(folder["enabled"]) if editing else True

        c = self.content
        c.add_widget(heading("Add / Edit Folder"))
        self.name_field = FormField(
            "Backup name", hint="For example: Lectures",
            text=folder["name"] if editing else "")
        self.path_field = FormField(
            "Folder path on phone", hint="/Documents/Lectures",
            text=folder["path"] if editing else "")
        c.add_widget(self.name_field)
        c.add_widget(self.path_field)
        self.toggle = PrimaryButton(self._toggle_text(), variant="grey",
                                    on_tap=self.toggle_auto)
        c.add_widget(self.toggle)
        c.add_widget(spacer(4))
        c.add_widget(PrimaryButton("Save", on_tap=self.save))
        c.add_widget(PrimaryButton("Cancel", variant="outlined",
                                   on_tap=app.back))
        if editing:
            c.add_widget(PrimaryButton("Remove folder", variant="outlined",
                                       on_tap=self.ask_remove))

    def _toggle_text(self):
        return "Auto-backup: %s" % ("ON" if self.auto_on else "OFF")

    def toggle_auto(self):
        self.auto_on = not self.auto_on
        self.toggle.label.text = self._toggle_text().upper()

    def save(self):
        app = App.get_running_app()
        name_error = validators.validate_folder_name(self.name_field.value)
        path_error = validators.validate_folder_path(self.path_field.value)
        self.name_field.set_error(name_error)
        self.path_field.set_error(path_error)
        if name_error or path_error:
            return
        try:
            if self.folder_id:
                app.db.update_folder(self.folder_id,
                                     name=self.name_field.value,
                                     path=self.path_field.value,
                                     enabled=self.auto_on)
            else:
                app.db.add_folder(self.name_field.value,
                                  self.path_field.value, self.auto_on)
        except ValueError as error:  # e.g. folder already in the list
            self.path_field.set_error(str(error))
            return
        app.back()

    def ask_remove(self):
        confirm(
            "Remove folder?",
            "The folder is removed from the backup list. Files already "
            "backed up on your laptop are not deleted.",
            on_yes=self.remove, yes_text="Remove")

    def remove(self):
        app = App.get_running_app()
        app.db.remove_folder(self.folder_id)
        app.back()
