# AI Gym Coach

This folder contains the final-semester build. It extends the earlier chat with a saved training profile, a day-wise routine view, exercise reference images, and browser speech controls.

## Run on Windows

Target: a 64-bit Windows 10/11 PC with a dual-core CPU, 4 GB RAM minimum (8 GB recommended), 5 GB free disk space, and internet access. Install Python 3.11+ and Node.js 20.19+ before setup. Use a current Chrome or Edge browser. A dedicated GPU/WebGPU is not needed; Gemini handles model inference online. Setup was run on one laptop; other Windows setups have not been tried.

1. Add your Gemini API key to the repository root `.env` file (steps below).
2. Run `setup.bat` from this folder and wait for `SETUP COMPLETE`.
3. Run `run.bat`. The browser opens at `http://127.0.0.1:8000`; if that port is busy, the run window shows the address it used.
4. To stop the app, close the window that `run.bat` opened, or double-click `stop.bat` in this folder.

The profile is saved in the local `data/profile.sqlite3` file. The profile form explains that the saved details are sent to Google Gemini with chat requests. Use **Delete profile** to remove the saved details.

Voice input and read-aloud controls depend on browser support. Microphone permission is requested only after the user presses the microphone button.

## Get a Gemini API key and add it

The app needs a Gemini API key from Google. The free tier is enough for trying the app, but it has request limits.

1. Open https://aistudio.google.com/apikey in your browser and sign in with a Google account.
2. Choose **Create API key** and copy the key. Treat it like a password: do not share it, post it or commit it.
3. In the repository root folder (two folders above this one; it holds `README.md` and `.env.example`), make a copy of `.env.example` and name the copy `.env`. If you run `setup.bat` first, it creates this file for you and stops with a message.
4. Open `.env` in Notepad. Paste the key after the equals sign on this line, with no spaces and no quotes:

   `GEMINI_API_KEY=your-key-here`

5. Save the file, then run `setup.bat` again. The setup window prints "Gemini API key is present" when the key is found.

The optional line `GEMINI_MODEL=gemini-3.1-flash-lite` chooses the model. You can leave it as it is. The `.env` file stays on your computer and is never uploaded.

## Main parts

- `app/profile_store.py` saves one editable profile in SQLite.
- `app/coach.py` sends the chat, conversation, and saved profile to Gemini.
- `app/response_parser.py` validates the optional structured routine and exercise image markers.
- `frontend/src/` contains the React profile, coach, routine, and speech controls.
- `frontend/public/exercises/` contains the static exercise image library.

This app gives general fitness guidance. It does not diagnose injuries or assess exercise form.

The understanding guide for the final-semester viva is `finalsem\docs\KT_FINALSEM.md`, with Word and PDF copies in the same folder.
