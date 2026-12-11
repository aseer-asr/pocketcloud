"""Tests for the pure-Python logic (no Kivy needed).

Run from the project root:  python -m unittest discover -s tests -v
"""
import copy
import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "mobile"))

import data  # noqa: E402
import theme  # noqa: E402
import validators  # noqa: E402


class TestValidators(unittest.TestCase):
    def test_pairing_code(self):
        self.assertIsNone(validators.validate_pairing_code("123456"))
        self.assertIsNone(validators.validate_pairing_code(" 123456 "))
        for bad in ("48", "", "12345a", "1234567", None):
            self.assertIsNotNone(validators.validate_pairing_code(bad), bad)

    def test_folder_name(self):
        self.assertIsNone(validators.validate_folder_name("Lectures"))
        self.assertIsNotNone(validators.validate_folder_name("Le"))
        self.assertIsNotNone(validators.validate_folder_name("   a  "))

    def test_folder_path(self):
        self.assertIsNone(validators.validate_folder_path("/Documents"))
        self.assertIsNotNone(validators.validate_folder_path("Documents/Lectures"))
        self.assertIsNotNone(validators.validate_folder_path(""))


class TestData(unittest.TestCase):
    def test_search(self):
        self.assertEqual(len(data.search_files("")), len(data.FILES))
        self.assertEqual([f["name"] for f in data.search_files("LECT")],
                         ["Lecture.pdf"])
        self.assertEqual(data.search_files("zzz"), [])

    def test_greeting(self):
        self.assertTrue(data.greeting(datetime(2026, 1, 1, 9)).startswith("Good morning"))
        self.assertTrue(data.greeting(datetime(2026, 1, 1, 14)).startswith("Good afternoon"))
        self.assertTrue(data.greeting(datetime(2026, 1, 1, 20)).startswith("Good evening"))

    def test_save_folder(self):
        saved = copy.deepcopy(data.FOLDERS)
        try:
            n = len(data.FOLDERS)
            data.save_folder(None, "Lectures", "/Documents/Lectures", True)
            self.assertEqual(len(data.FOLDERS), n + 1)
            first = data.FOLDERS[0]
            data.save_folder(first, "Renamed", "/x", False)
            self.assertEqual(data.FOLDERS[0]["name"], "Renamed")
            self.assertFalse(data.FOLDERS[0]["enabled"])
        finally:
            data.FOLDERS[:] = saved

    def test_progress(self):
        items = copy.deepcopy(data.PROGRESS_ITEMS)
        data.advance_progress(items)
        self.assertEqual(items[1]["percent"], 70)
        self.assertEqual(items[1]["status"], "Uploading")
        data.advance_progress(items, paused=True)
        self.assertEqual(items[1]["percent"], 70)
        self.assertEqual(items[1]["status"], "Paused")
        for _ in range(10):
            data.advance_progress(items)
        self.assertEqual(items[1]["status"], "Completed")
        self.assertEqual(items[2]["status"], "Uploading")
        for _ in range(30):
            data.advance_progress(items)
        self.assertTrue(all(i["percent"] == 100 for i in items))
        self.assertTrue(all(i["status"] == "Completed" for i in items))


class TestTheme(unittest.TestCase):
    def test_hex(self):
        self.assertEqual(theme.hex_to_rgba("#FFFFFF"), (1.0, 1.0, 1.0, 1.0))
        with self.assertRaises(ValueError):
            theme.hex_to_rgba("#FFF")


if __name__ == "__main__":
    unittest.main()
