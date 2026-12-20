"""Tests for mobile/db.py using a real SQLite database.

Run from the project root:  python -m unittest discover -s tests -v
"""
import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "mobile"))

import db  # noqa: E402


class DbTestCase(unittest.TestCase):
    def setUp(self):
        self.db = db.Database(":memory:")

    def tearDown(self):
        self.db.close()


class TestFolders(DbTestCase):
    def test_add_and_list(self):  # FR01, FR02
        fid = self.db.add_folder("Lectures", "/Documents/Lectures")
        rows = self.db.list_folders()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], fid)
        self.assertEqual(rows[0]["name"], "Lectures")
        self.assertEqual(rows[0]["enabled"], 1)

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.db.add_folder("Le", "/Documents")
        with self.assertRaises(ValueError):
            self.db.add_folder("Lectures", "Documents/Lectures")
        self.assertEqual(self.db.list_folders(), [])

    def test_duplicate_path(self):
        self.db.add_folder("Lectures", "/Documents/Lectures")
        with self.assertRaises(ValueError):
            self.db.add_folder("Other name", "/Documents/Lectures")

    def test_edit_name_and_enabled(self):  # FR03
        fid = self.db.add_folder("Lectures", "/Documents/Lectures")
        self.db.update_folder(fid, name="Uni Lectures", enabled=False)
        row = self.db.get_folder(fid)
        self.assertEqual(row["name"], "Uni Lectures")
        self.assertEqual(row["enabled"], 0)
        self.assertEqual(row["path"], "/Documents/Lectures")

    def test_edit_validation_keeps_old_data(self):
        fid = self.db.add_folder("Lectures", "/Documents/Lectures")
        with self.assertRaises(ValueError):
            self.db.update_folder(fid, name="x")
        self.assertEqual(self.db.get_folder(fid)["name"], "Lectures")

    def test_edit_missing_folder(self):
        with self.assertRaises(KeyError):
            self.db.update_folder(999, name="Something")

    def test_remove_keeps_items(self):  # FR04
        fid = self.db.add_folder("Lectures", "/Documents/Lectures")
        item = self.db.add_item("Lecture.pdf", 100, folder_id=fid,
                                status="completed")
        self.assertTrue(self.db.remove_folder(fid))
        self.assertEqual(self.db.list_folders(), [])
        kept = self.db.get_item(item)
        self.assertIsNotNone(kept)
        self.assertIsNone(kept["folder_id"])
        self.assertFalse(self.db.remove_folder(fid))


class TestItems(DbTestCase):
    def setUp(self):
        super().setUp()
        self.db.add_item("Holiday.jpg", 8_200_000, status="completed")
        self.db.add_item("Lecture.pdf", 5_100_000, status="completed")
        self.db.add_item("Video_1.mp4", 120_000_000)
        self.db.add_item("my_notes.TXT", 400)

    def test_types_detected(self):
        self.assertEqual(db.file_type_for("a.JPG"), "photo")
        self.assertEqual(db.file_type_for("a.mp4"), "video")
        self.assertEqual(db.file_type_for("a.mp3"), "music")
        self.assertEqual(db.file_type_for("a.pdf"), "document")
        self.assertEqual(db.file_type_for("noext"), "other")
        self.assertEqual(db.file_type_for("a.xyz"), "other")

    def test_browse_all(self):  # FR05
        self.assertEqual(len(self.db.list_items()), 4)

    def test_search_by_name(self):  # FR06
        names = [r["file_name"] for r in self.db.list_items("LECT")]
        self.assertEqual(names, ["Lecture.pdf"])
        self.assertEqual(self.db.list_items("zzz"), [])

    def test_filter_by_type_and_status(self):  # FR06
        photos = self.db.list_items(file_type="photo")
        self.assertEqual([r["file_name"] for r in photos], ["Holiday.jpg"])
        waiting = self.db.list_items(status="waiting")
        self.assertEqual({r["file_name"] for r in waiting},
                         {"Video_1.mp4", "my_notes.TXT"})

    def test_search_symbols_are_plain_text(self):
        self.assertEqual(self.db.list_items("%"), [])
        self.assertEqual(len(self.db.list_items("my_")), 1)
        self.assertEqual(self.db.list_items("' OR 1=1 --"), [])
        self.assertEqual(len(self.db.list_items()), 4)  # table still fine

    def test_bad_status_rejected(self):
        with self.assertRaises(ValueError):
            self.db.add_item("x.pdf", 1, status="done")

    def test_category_summary(self):
        summary = {r["file_type"]: (r["items"], r["total_bytes"])
                   for r in self.db.category_summary()}
        self.assertEqual(summary["photo"], (1, 8_200_000))
        self.assertEqual(summary["document"], (2, 5_100_400))


class TestQueueAndRetry(DbTestCase):
    def test_summary_counts_unfinished_only(self):
        self.db.add_item("a.pdf", 100)
        self.db.add_item("b.pdf", 200)
        self.db.add_item("c.pdf", 999, status="completed")
        self.assertEqual(self.db.queue_summary(),
                         {"files": 2, "pending_bytes": 300})

    def test_full_success_path(self):
        item = self.db.add_item("a.pdf", 100)
        self.db.start_transfer(item)
        self.assertEqual(self.db.get_item(item)["status"], "uploading")
        self.db.mark_completed(item)
        row = self.db.get_item(item)
        self.assertEqual(row["status"], "completed")
        self.assertIsNotNone(row["backed_up_at"])
        self.assertEqual(self.db.retry_list(), [])

    def test_failure_goes_to_retry_list(self):  # FR09
        item = self.db.add_item("a.pdf", 100)
        self.db.start_transfer(item)
        self.db.mark_failed(item, "Laptop not reachable")
        retry = self.db.retry_list()
        self.assertEqual(len(retry), 1)
        self.assertEqual(retry[0]["file_name"], "a.pdf")
        self.assertEqual(retry[0]["last_error"], "Laptop not reachable")
        self.assertEqual(retry[0]["attempts"], 1)

    def test_attempts_increase(self):
        item = self.db.add_item("a.pdf", 100)
        self.db.mark_failed(item, "e1")
        self.db.retry_transfer(item)
        self.db.start_transfer(item)
        self.db.mark_failed(item, "e2")
        self.assertEqual(self.db.retry_list()[0]["attempts"], 2)

    def test_retry_puts_item_back_to_waiting(self):
        item = self.db.add_item("a.pdf", 100)
        self.db.mark_failed(item, "boom")
        self.db.retry_transfer(item)
        self.assertEqual(self.db.get_item(item)["status"], "waiting")
        self.assertEqual(self.db.retry_list(), [])

    def test_retry_requires_failed_item(self):
        item = self.db.add_item("a.pdf", 100)
        with self.assertRaises(ValueError):
            self.db.retry_transfer(item)

    def test_interrupted_never_completed(self):  # NFR04
        item = self.db.add_item("big.mp4", 1000)
        self.db.start_transfer(item)
        changed = self.db.recover_interrupted()
        self.assertEqual(changed, 1)
        row = self.db.get_item(item)
        self.assertEqual(row["status"], "failed")
        self.assertIsNone(row["backed_up_at"])
        self.assertEqual(self.db.retry_list()[0]["last_error"], "Interrupted")
        self.assertEqual(self.db.recover_interrupted(), 0)

    def test_start_unknown_item(self):
        with self.assertRaises(KeyError):
            self.db.start_transfer(123)


class TestDevice(DbTestCase):
    def test_save_replace_clear(self):  # FR08 data part
        self.assertIsNone(self.db.get_device())
        self.db.save_device("Aseer-Laptop", "192.168.1.5", 8000, "tok1")
        self.db.save_device("New-Laptop", "192.168.1.9", 8001, "tok2")
        dev = self.db.get_device()
        self.assertEqual(dev["name"], "New-Laptop")
        self.assertEqual(dev["port"], 8001)
        count = self.db.conn.execute(
            "SELECT COUNT(*) FROM paired_device").fetchone()[0]
        self.assertEqual(count, 1)
        self.db.clear_device()
        self.assertIsNone(self.db.get_device())

    def test_bad_port(self):
        with self.assertRaises(ValueError):
            self.db.save_device("L", "1.2.3.4", 70000)


class TestPersistence(unittest.TestCase):
    def test_data_survives_restart(self):  # NFR02
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "pocketcloud.db")
        first = db.Database(path)
        fid = first.add_folder("Lectures", "/Documents/Lectures", False)
        item = first.add_item("a.pdf", 100)
        first.mark_failed(item, "offline")
        first.save_device("Aseer-Laptop", "192.168.1.5", 8000)
        first.close()  # "close the app"

        second = db.Database(path)  # "relaunch the app"
        try:
            self.assertEqual(second.get_folder(fid)["name"], "Lectures")
            self.assertEqual(second.get_folder(fid)["enabled"], 0)
            self.assertEqual(len(second.retry_list()), 1)
            self.assertEqual(second.get_device()["host"], "192.168.1.5")
            version = second.conn.execute("PRAGMA user_version").fetchone()[0]
            self.assertEqual(version, db.SCHEMA_VERSION)
        finally:
            second.close()
            os.remove(path)
            os.rmdir(folder)

    def test_database_rejects_bad_rows_directly(self):
        d = db.Database(":memory:")
        with self.assertRaises(sqlite3.IntegrityError):
            d.conn.execute(
                "INSERT INTO backup_items (file_name, file_type, status, "
                "created_at) VALUES ('x','other','done','now')")
        d.close()


if __name__ == "__main__":
    unittest.main()
