# Voice Over App

Simple FastAPI web app to convert text scripts into MP3 voice-overs using Microsoft Edge neural voices (`edge-tts`).

## What You Get

- Web UI to paste scripts and generate voice-over audio
- Voice selector from available Edge TTS voices
- Adjustable rate, pitch, and volume controls
- In-browser audio playback
- One-click MP3 download

## Tech Stack

- Python
- FastAPI + Uvicorn
- Jinja2 templates
- `edge-tts` for speech generation

## Requirements

- Python 3.10 or newer
- Internet connection (required by `edge-tts` to fetch voices and generate audio)

## Quick Start

### 1. Clone and enter the project

```bash
git clone https://github.com/Shmona/VoiceoverApp.git
cd voiceover_app
```

### 2. Create and activate a virtual environment

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

Open: `http://localhost:8000`

## How to Use

1. Open the app in your browser.
2. Paste or type your script.
3. Pick a voice.
4. Tune `Rate`, `Pitch`, and `Volume`.
5. Click **Generate Voice Over**.
6. Play the output audio or click **Download MP3**.

## API Endpoints

### `GET /`

Returns the web interface.

### `GET /api/voices`

Returns available voices from `edge-tts`.

### `POST /api/generate`

Generate an MP3 from text.

Request JSON:

```json
{
  "text": "Welcome to the voice over app.",
  "voice": "en-US-EmmaMultilingualNeural",
  "rate": -6,
  "pitch": -2,
  "volume": 0
}
```

Field rules:

- `text`: required, 1 to 10000 chars
- `voice`: optional, default `en-US-EmmaMultilingualNeural`
- `rate`: `-50` to `50` (percent)
- `pitch`: `-50` to `50` (Hz)
- `volume`: `-50` to `50` (percent)

Response JSON:

```json
{
  "file_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "audio_url": "/api/audio/<file_id>",
  "download_url": "/api/download/<file_id>"
}
```

### `GET /api/audio/{file_id}`

Stream generated MP3.

### `GET /api/download/{file_id}`

Download generated MP3.

## cURL Example

```bash
curl -X POST "http://localhost:8000/api/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "text":"This is a sample voice-over.",
    "voice":"en-US-EmmaMultilingualNeural",
    "rate":-6,
    "pitch":-2,
    "volume":0
  }'
```

## Project Structure

```text
voiceover_app/
├─ app.py                # FastAPI app and API routes
├─ requirements.txt      # Python dependencies
├─ templates/
│  └─ index.html         # Web UI
└─ outputs/              # Generated MP3 files
```

## Run in Production

Use a production process manager and disable reload:

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

## Troubleshooting

- Voices fail to load:
  - Check internet access and firewall/proxy restrictions.
- Generation fails with runtime/network error:
  - Retry and verify outbound connectivity.
- `ModuleNotFoundError`:
  - Confirm your virtual environment is activated and dependencies are installed.
- `Audio file not found`:
  - The `file_id` may be invalid or the file was removed from `outputs/`.

## Notes

- Generated MP3 files are stored in `outputs/`.
- This app has no authentication by default; do not expose it publicly without adding access controls.

## Contributing

Issues and pull requests are welcome.
