"""Testing helpers used by Settings > Developer tools.

They write REAL rows into the real database so that search, filters, the
queue and retry can be tried before real file scanning exists.
Remove the Developer tools section before the final delivery.
"""


def load_sample_data(db):
    """Add sample folders and items. Does nothing if items already exist."""
    if db.list_items():
        return 0
    if not db.list_folders():
        db.add_folder("Camera / Photos", "/DCIM/Camera", True)
        db.add_folder("Documents", "/Documents", True)
        db.add_folder("Downloads", "/Download", False)
    camera = db.list_folders()[0]["id"]
    samples = [
        ("Holiday.jpg", 8_598_323, "completed"),
        ("Lecture.pdf", 5_347_737, "completed"),
        ("IMG_084.jpg", 4_823_449, "completed"),
        ("Song_01.mp3", 7_130_316, "completed"),
        ("Notes.docx", 419_430, "completed"),
        ("Video_1.mp4", 125_829_120, "waiting"),
        ("Project_files.zip", 47_185_920, "waiting"),
        ("Backup_old.zip", 47_185_920, "failed"),
    ]
    for name, size, status in samples:
        item_id = db.add_item(name, size, folder_id=camera, status=status)
        if status == "failed":
            db.mark_failed(item_id, "Simulated: laptop not reachable")
    return len(samples)


def simulate_failure(db):
    """Make the first waiting item fail, so Retry can be tried.
    Returns the file name, or None if nothing is waiting."""
    waiting = db.list_items(status="waiting")
    if not waiting:
        return None
    item = waiting[-1]  # oldest first
    db.start_transfer(item["id"])
    db.mark_failed(item["id"], "Simulated: connection lost")
    return item["file_name"]
