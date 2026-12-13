"""Tests for formatting.py, sample_data.py and Database.clear_all_data."""
import os
import sys
import unittest
from datetime import timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "mobile"))

import db  # noqa: E402
import formatting  # noqa: E402
import sample_data  # noqa: E402


class TestFormatting(unittest.TestCase):
    def test_sizes(self):
        f = formatting.format_size
        self.assertEqual(f(0), "0 B")
        self.assertEqual(f(1023), "1023 B")
        self.assertEqual(f(1024), "1.0 KB")
        self.assertEqual(f(8_600_000), "8.2 MB")
        self.assertEqual(f(540 * 1024 * 1024), "540 MB")
        self.assertEqual(f(1_288_490_189), "1.2 GB")
        self.assertEqual(f(1_048_575), "1.0 MB")

    def test_date(self):
        self.assertEqual(formatting.format_date(
            "2026-10-28T10:00:00+00:00", tz=timezone.utc), "28 Oct")
        self.assertEqual(formatting.format_date(None), "")

    def test_caption(self):
        text = formatting.item_caption(
            125_829_120, "video", "waiting", None)
        self.assertEqual(text, "120 MB \u2022 Video \u2022 Waiting")
        done = formatting.item_caption(
            1024, "other", "completed", "2026-10-28T10:00:00+00:00")
        self.assertIn("Other", done)
        self.assertNotIn("Completed", done)


class TestSampleData(unittest.TestCase):
    def setUp(self):
        self.db = db.Database(":memory:")

    def tearDown(self):
        self.db.close()

    def test_load_once(self):
        self.assertEqual(sample_data.load_sample_data(self.db), 8)
        self.assertEqual(len(self.db.list_items()), 8)
        self.assertEqual(len(self.db.list_folders()), 3)
        self.assertEqual(sample_data.load_sample_data(self.db), 0)
        self.assertEqual(len(self.db.list_items()), 8)

    def test_sample_queue_state(self):
        sample_data.load_sample_data(self.db)
        self.assertEqual(self.db.queue_summary()["files"], 3)
        self.assertEqual(len(self.db.retry_list()), 1)

    def test_simulate_failure_and_retry(self):
        sample_data.load_sample_data(self.db)
        name = sample_data.simulate_failure(self.db)
        self.assertEqual(name, "Video_1.mp4")
        self.assertEqual(len(self.db.retry_list()), 2)
        for row in self.db.retry_list():
            self.db.retry_transfer(row["id"])
        self.assertEqual(self.db.retry_list(), [])
        self.assertEqual(len(self.db.list_items(status="waiting")), 3)

    def test_simulate_failure_nothing_waiting(self):
        self.assertIsNone(sample_data.simulate_failure(self.db))

    def test_clear_all(self):
        sample_data.load_sample_data(self.db)
        self.db.save_device("L", "1.2.3.4", 8000)
        self.db.clear_all_data()
        self.assertEqual(self.db.list_items(), [])
        self.assertEqual(self.db.list_folders(), [])
        self.assertEqual(self.db.retry_list(), [])
        self.assertIsNone(self.db.get_device())


if __name__ == "__main__":
    unittest.main()
