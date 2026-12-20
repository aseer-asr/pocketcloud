"""Pairing data: what the laptop QR code contains and how the phone checks it.

The QR code holds one short JSON text, for example:
  {"app":"PocketCloud","v":1,"name":"Aseer-Laptop",
   "host":"192.168.1.5","port":8000,"token":"<random secret>"}

Safety rules checked on the phone (never trust a scanned code blindly):
  * it must be a PocketCloud code of the version we understand
  * the address must be a private home/office network address (never a
    public internet address), so the app cannot be tricked into sending
    files to a stranger's server
  * the port and the secret token must look valid
No Kivy here, so everything is easy to test.
"""
import ipaddress
import json
import re

# Only these network ranges are accepted: the usual home / office Wi-Fi
# ranges, plus 127.x (this same computer) for testing.
ALLOWED_NETWORKS = [ipaddress.ip_network(n) for n in (
    "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8")]

APP_ID = "PocketCloud"
VERSION = 1
TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_-]{16,128}$")


class PairingError(ValueError):
    """Raised with a message that can be shown to the user."""


def parse_pairing_payload(text):
    """Check scanned text. Returns {'name','host','port','token'} or raises
    PairingError."""
    if not isinstance(text, str) or len(text) > 1000:
        raise PairingError("This is not a PocketCloud QR code")
    try:
        data = json.loads(text)
    except ValueError:
        raise PairingError("This is not a PocketCloud QR code")
    if not isinstance(data, dict) or data.get("app") != APP_ID:
        raise PairingError("This is not a PocketCloud QR code")
    if data.get("v") != VERSION:
        raise PairingError("This QR code is from a different PocketCloud version")

    name = data.get("name")
    if not isinstance(name, str) or not name.strip() or len(name) > 64:
        raise PairingError("The laptop name in the QR code is not valid")

    host = data.get("host")
    try:
        ip = ipaddress.ip_address(host) if isinstance(host, str) else None
    except ValueError:
        ip = None
    if ip is None:
        raise PairingError("The laptop address in the QR code is not valid")
    if ip.version != 4 or not any(ip in net for net in ALLOWED_NETWORKS):
        raise PairingError(
            "Only addresses on your home or office network are allowed")

    port = data.get("port")
    if type(port) is not int or not (1024 <= port <= 65535):
        raise PairingError("The port in the QR code is not valid")

    token = data.get("token")
    if not isinstance(token, str) or not TOKEN_PATTERN.match(token):
        raise PairingError("The secret code inside the QR code is not valid")

    return {"name": name.strip(), "host": str(ip), "port": port,
            "token": token}


def build_pairing_payload(name, host, port, token):
    """Make the QR text (used by the laptop script). Validates first."""
    data = {"app": APP_ID, "v": VERSION, "name": name, "host": host,
            "port": port, "token": token}
    text = json.dumps(data, separators=(",", ":"))
    parse_pairing_payload(text)  # raises PairingError if something is wrong
    return text


def pair_from_qr_text(database, text):
    """Validate scanned text and save the laptop in the database.
    If the text is invalid, the old pairing (if any) is left untouched."""
    info = parse_pairing_payload(text)
    database.save_device(info["name"], info["host"], info["port"],
                         info["token"])
    return info


def handle_scanned_text(database, text):
    """Used by the scan screen. Returns (ok, message) - never raises.
    The message is safe to show: it never contains the secret token."""
    try:
        info = pair_from_qr_text(database, text)
    except PairingError as error:
        return False, "Not accepted: %s" % error
    except ValueError as error:
        return False, "Could not save the pairing: %s" % error
    return True, "Paired with %s (%s:%d)" % (
        info["name"], info["host"], info["port"])
