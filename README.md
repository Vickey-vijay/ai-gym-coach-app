# AI Gym Coach

A browser-based AI gym coach for beginners and intermediate gym users. It helps users build a routine and ask exercise questions through a chat interface.

- **Mid-semester build** (`midsem/`): Gemini-powered chat for routines and exercise questions.
- **Final-semester build** (`finalsem/`): adds a saved local profile, structured routines, exercise references, and browser voice controls.


## Status

| Stage | State |
|---|---|
| Mid-semester build | Built, tested and launched from a clean copy: [application](midsem/project/) |
| Final-semester build | Built, tested and launched from a clean copy: [application](finalsem/project/) |

## Get a Gemini API key and add it

The app needs a Gemini API key from Google. The free tier is enough for trying the app, but it has request limits.

1. Open https://aistudio.google.com/apikey in your browser and sign in with a Google account.
2. Choose **Create API key** and copy the key. Treat it like a password: do not share it, post it or commit it.
3. In the repository root folder (the folder that holds `README.md` and `.env.example`), make a copy of `.env.example` and name the copy `.env`. If you run `setup.bat` first, it creates this file for you and stops with a message.
4. Open `.env` in Notepad. Paste the key after the equals sign on this line, with no spaces and no quotes:

   `GEMINI_API_KEY=your-key-here`

5. Save the file, then run `setup.bat` again. The setup window prints "Gemini API key is present" when the key is found.

The optional line `GEMINI_MODEL=gemini-3.1-flash-lite` chooses the model. You can leave it as it is. The `.env` file stays on your computer and is never uploaded.

## Install the mid-semester build

You need Windows, Python 3.11 or newer, and Node.js 20.19 or newer. The application needs internet access and a Gemini API key.

1. Clone this repository.
2. Add your Gemini API key to the repository root `.env` file, as described in "Get a Gemini API key and add it" above. The key stays in the backend and is not sent to the browser.
3. Open `midsem\project` and double-click `setup.bat`. Wait for `SETUP COMPLETE`. If it fails, the window explains the fix and writes details to `setup.log`.
4. Double-click `run.bat`. The app opens in your browser at `http://127.0.0.1:8000`. If that port is busy, the run window shows the address it used instead.
5. To stop the app, close the run window or double-click `stop.bat` in the same folder (see "Stopping the application" below).

## For developers

```
cd midsem\project
setup.bat
.venv\Scripts\python.exe -m pytest tests
run.bat
```

Keys live in the ignored repository-root `.env` file. `.env.example` lists the required key name. Never commit a key.

## Install the final-semester build

Designed for a typical low-to-mid-tier 64-bit Windows PC: Windows 10/11, a dual-core processor, 4 GB RAM minimum (8 GB recommended), and 5 GB free disk space. Python 3.11+, Node.js 20.19+, a current Chrome or Edge browser, and internet access are needed. No dedicated GPU is required because Gemini runs online.

Use the same root `.env` Gemini key (see "Get a Gemini API key and add it" above). Open `finalsem\project`, run `setup.bat`, then run `run.bat`. The profile is stored in `finalsem\project\data\profile.sqlite3` on the same computer. The profile page explains that its details are included with chat requests to Gemini. These requirements are planning figures; setup was run on one laptop.

## Stopping the application

Close the window that `run.bat` opened, or double-click `stop.bat` in the same folder. Either one stops the app completely, and `stop.bat` also closes the run window. If port 8000 is busy, the app starts on the next free port and the run window shows the address. The browser tab of a stopped app stays open and shows that it is not responding; close it by hand.

## Repository layout

```
README.md          setup, run, structure, versions, status
midsem/
  project/         mid-semester application, setup.bat, run.bat, tests
finalsem/
  project/         final-semester application
```
