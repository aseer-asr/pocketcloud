# PocketCloud

Personal Android backup app that copies selected phone files to the user's
own Windows laptop over local Wi-Fi. Built with Python and Kivy.

Student: Aseer Ahmed (B24F1446SE019) - Mobile Application Development

## Status

Early development. Only the project skeleton exists. No app features are
implemented yet. This README will be updated as features are completed and tested.

## Project structure

| Path | Purpose |
|---|---|
| `mobile/` | Kivy Android app (`main.py`, `theme.py`, `data.py`, `components.py`, `screens/`) |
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
