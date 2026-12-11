# PocketCloud

Personal Android backup app that copies selected phone files to the user's
own Windows laptop over local Wi-Fi. Built with Python and Kivy.

Student: Aseer Ahmed (B24F1446SE019) - Mobile Application Development

## Status

Assignment 2 stage (UI only). The 8 Kivy screens, navigation and reusable
components are written with **dummy data**. Nothing is saved to disk, QR
scanning is simulated, and no file is transferred yet. SQLite, real QR
scanning and backup transfers are planned for Assignments 3 and 4.

## Project structure

| Path | Purpose |
|---|---|
| `mobile/` | Kivy app (`main.py`, `theme.py`, `data.py`, `components.py`, `validators.py`, `screens/`) |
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
