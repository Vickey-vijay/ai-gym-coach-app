# AI Gym Coach (mid-semester build)

This folder contains the mid-semester build: a browser chat with a gym coach powered by Google Gemini.

## Run on Windows

You need Windows 10/11, Python 3.11 or newer, Node.js 20.19 or newer, and internet access.

1. Add your Gemini API key to the `.env` file in the repository root folder (the folder that holds `README.md` and `.env.example`, two folders above this one). If the file does not exist yet, `setup.bat` creates it from `.env.example` and prints its location. Paste the key after `GEMINI_API_KEY=`, with no spaces and no quotes, and save the file. The full steps for getting a key are in the repository `README.md`.
2. Run `setup.bat` from this folder and wait for `SETUP COMPLETE`. If it stops, the window says what to fix and `setup.log` has the details.
3. Run `run.bat`. The browser opens at `http://127.0.0.1:8000`. If that port is busy, the app starts on the next free port and the run window shows the address.

## Stopping the application

Close the window that `run.bat` opened, or double-click `stop.bat` in this folder. Either one stops the app completely, and `stop.bat` also closes the run window. The browser tab of a stopped app stays open and shows that it is not responding; close it by hand.

## Tests

```
.venv\Scripts\python.exe -m pytest tests
```

This app gives general fitness guidance. It does not diagnose injuries or assess exercise form.
