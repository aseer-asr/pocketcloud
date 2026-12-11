"""Input validation rules (no Kivy here, so they are easy to test).

Each function returns an error message (str) or None when the input is valid.
Messages match the Assignment 2 screenshots.
"""


def validate_pairing_code(code):
    code = (code or "").strip()
    if len(code) != 6 or not (code.isascii() and code.isdigit()):
        return "Enter the 6-digit code shown on your laptop"
    return None


def validate_folder_name(name):
    if len((name or "").strip()) < 3:
        return "Name must be at least 3 characters"
    return None


def validate_folder_path(path):
    if not (path or "").strip().startswith("/"):
        return "Path must start with /"
    return None
