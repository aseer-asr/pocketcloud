# PocketCloud

Personal Android backup app that copies selected phone files to the user's
own Windows laptop over local Wi-Fi. Built with Python and Kivy.

Student: Aseer Ahmed (B24F1446SE019) - Mobile Application Development

## Status

Assignment 3 stage (in progress). The 8 Kivy screens, navigation and reusable
components are connected to a local SQLite database: folders (add, edit,
enable, remove), recorded backup items with search and type filter, a transfer
queue with a retry list, and data that survives an app restart.
QR pairing: the laptop script (`server/pairing_qr.py`) shows a QR code and the
app scans it with the camera, checks it and stores the laptop in the database
(verified with a Windows webcam; the Android camera is not tested yet).
Still pending: real file scanning, and sending files to the laptop (Assignment 4).

## Project structure

| Path | Purpose |
|---|---|
| `mobile/` | Kivy app (`main.py`, `theme.py`, `db.py`, `components.py`, `validators.py`, `formatting.py`, `screens/`) |
| `tests/` | Unit tests for the non-UI logic |
| `server/` | Optional FastAPI laptop server (not started) |
| `docs/` | Reports, diagrams and screenshots |
| `requirements.txt` | Python dependencies |

## Run on a computer (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python mobile/main.py
```

## Technology

Python 3, Kivy, SQLite, FastAPI (optional), Buildozer (APK build in WSL/Ubuntu).

## Tests

```
python -m unittest discover -s tests -v
```
