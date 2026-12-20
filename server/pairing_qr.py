"""Laptop side: create the pairing QR code that the phone scans.

Run from the project root (with the virtual environment active):
    python server/pairing_qr.py

It makes a NEW secret token every time, saves it in server_data/pairing.json
(the laptop server will use it later) and shows the QR code as a picture.
Keep the picture private: anyone who can scan it can pair with your laptop.
"""
import argparse
import json
import os
import secrets
import socket
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mobile"))

import pairing_data  # noqa: E402

DEFAULT_PORT = 8000
DEFAULT_DATA_DIR = os.path.join(HERE, "..", "server_data")


def detect_lan_ip():
    """Find this laptop's address on the local network.
    (A UDP 'connect' only picks the network card; no data is sent.)"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("10.255.255.255", 1))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def make_pairing(name, host, port):
    """Returns (qr_text, token)."""
    token = secrets.token_urlsafe(24)
    return pairing_data.build_pairing_payload(name, host, port, token), token


def save_pairing_file(data_dir, name, host, port, token):
    os.makedirs(data_dir, exist_ok=True)
    path = os.path.join(data_dir, "pairing.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"name": name, "host": host, "port": port,
                   "token": token}, handle, indent=2)
    return path


def make_qr_png(text, path):
    try:
        import qrcode
    except ImportError:
        sys.exit("The 'qrcode' package is missing. Run:\n"
                 "    pip install -r server/requirements.txt")
    qrcode.make(text).save(path)


def main():
    parser = argparse.ArgumentParser(description="Create the PocketCloud pairing QR code")
    parser.add_argument("--host", help="laptop address (default: detected)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--name", help="laptop name (default: computer name)")
    parser.add_argument("--no-open", action="store_true",
                        help="do not open the picture automatically")
    args = parser.parse_args()

    name = args.name or socket.gethostname()
    host = args.host or detect_lan_ip()
    try:
        text, token = make_pairing(name, host, args.port)
    except pairing_data.PairingError as error:
        sys.exit("Cannot make a pairing code: %s\n"
                 "Tip: connect to your Wi-Fi, or pass --host 192.168.x.x" % error)

    data_dir = os.path.abspath(DEFAULT_DATA_DIR)
    save_pairing_file(data_dir, name, host, args.port, token)
    png_path = os.path.join(data_dir, "pairing_qr.png")
    make_qr_png(text, png_path)

    print("Laptop name : %s" % name)
    print("Address     : %s:%d" % (host, args.port))
    print("QR picture  : %s" % png_path)
    print("Keep this QR private. Run the script again to make a new one.")
    if not args.no_open and os.name == "nt":
        os.startfile(png_path)


if __name__ == "__main__":
    main()
