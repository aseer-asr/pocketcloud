# server/

Laptop side of PocketCloud.

| File | Purpose |
|---|---|
| `pairing_qr.py` | Creates the pairing QR code the phone scans (working) |
| `requirements.txt` | Packages for the laptop side |

The FastAPI file-receiving server is an optional (Could) feature that needs
instructor approval and is not started yet.

Pairing data is stored in `server_data/` (ignored by Git, it contains a secret).
