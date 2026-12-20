"""Tests for pairing_data.py and the laptop script server/pairing_qr.py."""
import ipaddress
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "mobile"))
sys.path.insert(0, os.path.join(ROOT, "server"))

import db  # noqa: E402
import pairing_data as pd  # noqa: E402
import pairing_qr  # noqa: E402

TOKEN = "A" * 16 + "bc-_09" * 3


def good(**changes):
    data = {"app": "PocketCloud", "v": 1, "name": "Aseer-Laptop",
            "host": "192.168.1.5", "port": 8000, "token": TOKEN}
    data.update(changes)
    return json.dumps(data)


class TestParse(unittest.TestCase):
    def test_valid(self):
        info = pd.parse_pairing_payload(good())
        self.assertEqual(info, {"name": "Aseer-Laptop", "host": "192.168.1.5",
                                "port": 8000, "token": TOKEN})

    def test_build_roundtrip(self):
        text = pd.build_pairing_payload("Aseer-Laptop", "10.0.0.7", 8123, TOKEN)
        self.assertEqual(pd.parse_pairing_payload(text)["host"], "10.0.0.7")

    def test_not_json_or_not_ours(self):
        for bad in ("hello", "", "123", "[]", "null", None, 5,
                    "https://example.com", good(app="Other"), "x" * 2000):
            with self.assertRaises(pd.PairingError, msg=repr(bad)[:30]):
                pd.parse_pairing_payload(bad)

    def test_version(self):
        with self.assertRaises(pd.PairingError):
            pd.parse_pairing_payload(good(v=2))

    def test_public_and_odd_addresses_rejected(self):
        for host in ("8.8.8.8", "142.250.1.1", "0.0.0.0", "169.254.1.1",
                     "224.0.0.1", "0.0.0.5", "240.0.0.1", "100.64.0.1",
                     "172.32.0.1", " 192.168.1.5", "::1", "example.com", "", None, 5):
            with self.assertRaises(pd.PairingError, msg=str(host)):
                pd.parse_pairing_payload(good(host=host))

    def test_private_addresses_accepted(self):
        for host in ("192.168.0.20", "10.1.2.3", "172.16.5.5", "127.0.0.1"):
            self.assertEqual(
                pd.parse_pairing_payload(good(host=host))["host"], host)

    def test_port(self):
        for port in (0, 80, 1023, 65536, -1, "8000", 8000.5, True, None):
            with self.assertRaises(pd.PairingError, msg=str(port)):
                pd.parse_pairing_payload(good(port=port))
        self.assertEqual(pd.parse_pairing_payload(good(port=1024))["port"], 1024)

    def test_token(self):
        for token in ("short", "has space " * 3, "bad/char/" * 4, "", None,
                      "a" * 129, 12345):
            with self.assertRaises(pd.PairingError, msg=str(token)):
                pd.parse_pairing_payload(good(token=token))

    def test_name(self):
        for name in ("", "   ", None, "n" * 65, 7):
            with self.assertRaises(pd.PairingError, msg=str(name)):
                pd.parse_pairing_payload(good(name=name))

    def test_build_refuses_bad_input(self):
        with self.assertRaises(pd.PairingError):
            pd.build_pairing_payload("L", "8.8.8.8", 8000, TOKEN)


class TestSaveToDatabase(unittest.TestCase):
    def setUp(self):
        self.db = db.Database(":memory:")

    def tearDown(self):
        self.db.close()

    def test_pair_saves_device(self):
        pd.pair_from_qr_text(self.db, good())
        dev = self.db.get_device()
        self.assertEqual((dev["name"], dev["host"], dev["port"]),
                         ("Aseer-Laptop", "192.168.1.5", 8000))
        self.assertEqual(dev["pair_token"], TOKEN)

    def test_second_pair_replaces_first(self):
        pd.pair_from_qr_text(self.db, good())
        pd.pair_from_qr_text(self.db, good(name="Other", host="10.0.0.9"))
        self.assertEqual(self.db.get_device()["name"], "Other")

    def test_bad_scan_keeps_old_pairing(self):
        pd.pair_from_qr_text(self.db, good())
        with self.assertRaises(pd.PairingError):
            pd.pair_from_qr_text(self.db, "https://evil.example")
        self.assertEqual(self.db.get_device()["name"], "Aseer-Laptop")


class TestHandleScannedText(unittest.TestCase):
    def setUp(self):
        self.db = db.Database(":memory:")

    def tearDown(self):
        self.db.close()

    def test_good_scan(self):
        ok, message = pd.handle_scanned_text(self.db, good())
        self.assertTrue(ok)
        self.assertIn("Aseer-Laptop", message)
        self.assertNotIn(TOKEN, message)
        self.assertEqual(self.db.get_device()["host"], "192.168.1.5")

    def test_bad_scans_do_not_raise_or_save(self):
        for bad in ("hello", "", good(host="8.8.8.8"), good(v=9), None):
            ok, message = pd.handle_scanned_text(self.db, bad)
            self.assertFalse(ok)
            self.assertTrue(message.startswith("Not accepted"))
            self.assertNotIn(TOKEN, message)
        self.assertIsNone(self.db.get_device())


class TestLaptopScript(unittest.TestCase):
    def test_detect_ip_is_valid_ipv4(self):
        ipaddress.IPv4Address(pairing_qr.detect_lan_ip())

    def test_make_pairing(self):
        text, token = pairing_qr.make_pairing("Lap", "192.168.1.5", 8000)
        info = pd.parse_pairing_payload(text)
        self.assertEqual(info["token"], token)
        self.assertGreaterEqual(len(token), 16)
        other = pairing_qr.make_pairing("Lap", "192.168.1.5", 8000)[1]
        self.assertNotEqual(token, other)  # new secret each time

    def test_make_pairing_rejects_public_ip(self):
        with self.assertRaises(pd.PairingError):
            pairing_qr.make_pairing("Lap", "8.8.8.8", 8000)

    def test_save_pairing_file(self):
        folder = tempfile.mkdtemp()
        path = pairing_qr.save_pairing_file(
            os.path.join(folder, "sub"), "Lap", "192.168.1.5", 8000, TOKEN)
        with open(path, encoding="utf-8") as handle:
            saved = json.load(handle)
        self.assertEqual(saved["token"], TOKEN)
        os.remove(path)
        os.rmdir(os.path.dirname(path))
        os.rmdir(folder)


if __name__ == "__main__":
    unittest.main()
