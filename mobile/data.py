"""Dummy (hard-coded) data for the Assignment 2 UI stage.

Nothing here is saved to disk. Changes made while the app runs live in memory
only and disappear on restart. In Assignment 3 the SQLite database replaces this.
"""
from datetime import datetime

USER_NAME = "Aseer"

LAPTOP = {
    "name": "Aseer-Laptop",
    "connected": True,
    "network": "Home Wi-Fi",
    "note": "local backup ready",
}

QUEUE = {"files": 3, "pending_mb": 540}

CATEGORIES = [
    {"name": "Photos", "items": 124, "size": "1.2 GB"},
    {"name": "Documents", "items": 35, "size": "180 MB"},
    {"name": "Music", "items": 21, "size": "320 MB"},
]

FILES = [
    {"name": "Holiday.jpg", "size": "8.2 MB", "type": "Photo", "backed_up": "28 Oct"},
    {"name": "Lecture.pdf", "size": "5.1 MB", "type": "Document", "backed_up": "28 Oct"},
    {"name": "IMG_084.jpg", "size": "4.6 MB", "type": "Photo", "backed_up": "27 Oct"},
    {"name": "Notes.docx", "size": "0.4 MB", "type": "Document", "backed_up": "26 Oct"},
    {"name": "Song_01.mp3", "size": "6.8 MB", "type": "Music", "backed_up": "25 Oct"},
]

FOLDERS = [
    {"name": "Camera / Photos", "path": "/DCIM/Camera", "enabled": True},
    {"name": "Videos", "path": "/Movies", "enabled": True},
    {"name": "Documents", "path": "/Documents", "enabled": True},
    {"name": "Music", "path": "/Music", "enabled": True},
    {"name": "Downloads", "path": "/Download", "enabled": False},
]

PROGRESS_ITEMS = [
    {"name": "Lecture.pdf", "percent": 100, "status": "Completed"},
    {"name": "IMG_084.jpg", "percent": 65, "status": "Uploading"},
    {"name": "Video_1.mp4", "percent": 0, "status": "Queued"},
]

HISTORY = [
    {"name": "Lecture.pdf", "detail": "5.1 MB \u2022 28 Oct", "status": "Completed"},
    {"name": "Holiday.jpg", "detail": "8.2 MB \u2022 28 Oct", "status": "Completed"},
    {"name": "Video_1.mp4", "detail": "120 MB \u2022 Laptop offline", "status": "Waiting"},
    {"name": "Backup_old.zip", "detail": "45 MB \u2022 Connection lost", "status": "Failed"},
]

SETTINGS = [
    {"title": "Auto-backup", "caption": "Enabled when reachable on Wi-Fi"},
    {"title": "Storage device", "caption": "Aseer-Laptop \u2022 Connected"},
    {"title": "Keep deleted phone files", "caption": "ON \u2022 laptop copy remains"},
    {"title": "Connection mode", "caption": "Local network \u2022 Remote later"},
    {"title": "Backup preferences", "caption": "Notifications / file types"},
]


def greeting(now=None):
    hour = (now or datetime.now()).hour
    if hour < 12:
        part = "Good morning"
    elif hour < 18:
        part = "Good afternoon"
    else:
        part = "Good evening"
    return "%s, %s" % (part, USER_NAME)


def search_files(query, files=None):
    """Return files whose name contains the query (case-insensitive)."""
    files = FILES if files is None else files
    q = (query or "").strip().lower()
    if not q:
        return list(files)
    return [f for f in files if q in f["name"].lower()]


def save_folder(folder, name, path, enabled):
    """Edit an existing folder dict, or add a new one (in memory only)."""
    if folder is not None:
        folder.update({"name": name, "path": path, "enabled": enabled})
        return folder
    new_folder = {"name": name, "path": path, "enabled": enabled}
    FOLDERS.append(new_folder)
    return new_folder


def advance_progress(items, paused=False, step=5):
    """Move the first unfinished item forward (fake progress for the demo)."""
    active = next((i for i, it in enumerate(items) if it["percent"] < 100), None)
    if active is not None and not paused:
        items[active]["percent"] = min(100, items[active]["percent"] + step)
    active = next((i for i, it in enumerate(items) if it["percent"] < 100), None)
    for i, it in enumerate(items):
        if it["percent"] >= 100:
            it["status"] = "Completed"
        elif i == active:
            it["status"] = "Paused" if paused else "Uploading"
        else:
            it["status"] = "Queued"
