"""Text formatting helpers (no Kivy, so they are easy to test)."""
from datetime import datetime


def format_size(num_bytes):
    """8598323 -> '8.2 MB', 540 MB -> '540 MB'."""
    n = float(num_bytes)
    if n < 1024:
        return "%d B" % n
    for unit in ("KB", "MB", "GB", "TB"):
        n /= 1024
        if round(n, 1) < 1024 or unit == "TB":
            value = round(n, 1)
            return ("%.0f %s" if value >= 100 else "%.1f %s") % (value, unit)


def format_date(iso_text, tz=None):
    """'2026-10-28T10:00:00+00:00' -> '28 Oct' (in local time by default)."""
    if not iso_text:
        return ""
    moment = datetime.fromisoformat(iso_text).astimezone(tz)
    return "%d %s" % (moment.day, moment.strftime("%b"))


def type_label(file_type):
    return {"photo": "Photo", "video": "Video", "music": "Music",
            "document": "Document"}.get(file_type, "Other")


def item_caption(size_bytes, file_type, status, backed_up_at):
    """'8.2 MB \u2022 Photo \u2022 28 Oct' or '120 MB \u2022 Video \u2022 Waiting'."""
    last = (format_date(backed_up_at)
            if status == "completed" and backed_up_at else status.capitalize())
    return " \u2022 ".join([format_size(size_bytes), type_label(file_type), last])
