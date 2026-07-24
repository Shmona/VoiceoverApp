from __future__ import annotations

import re
import uuid
from pathlib import Path

import edge_tts
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Voice Over App")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

VOICE_CACHE: list[dict] | None = None
FILE_ID_PATTERN = re.compile(r"^[0-9a-fA-F-]{36}$")
DEFAULT_VOICE = "en-US-EmmaMultilingualNeural"
PREFERRED_FEMALE_VOICES = (
    DEFAULT_VOICE,
    "en-US-JennyNeural",
    "en-US-AriaNeural",
)
DEFAULT_RATE = -6
DEFAULT_PITCH = -2
DEFAULT_VOLUME = 0


class GenerateRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10000)
    voice: str = Field(default=DEFAULT_VOICE, min_length=3, max_length=100)
    rate: int = Field(default=DEFAULT_RATE, ge=-50, le=50)
    pitch: int = Field(default=DEFAULT_PITCH, ge=-50, le=50)
    volume: int = Field(default=DEFAULT_VOLUME, ge=-50, le=50)


def _rate_value(value: int) -> str:
    return f"{value:+d}%"


def _pitch_value(value: int) -> str:
    return f"{value:+d}Hz"


def _volume_value(value: int) -> str:
    return f"{value:+d}%"


def _audio_path(file_id: str) -> Path:
    if not FILE_ID_PATTERN.match(file_id):
        raise HTTPException(status_code=400, detail="Invalid file id")

    path = OUTPUT_DIR / f"{file_id}.mp3"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found")
    return path


def _normalize_script(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if cleaned and cleaned[-1] not in ".!?":
        cleaned += "."
    return cleaned


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "default_rate": DEFAULT_RATE,
            "default_pitch": DEFAULT_PITCH,
            "default_volume": DEFAULT_VOLUME,
            "preferred_voices": list(PREFERRED_FEMALE_VOICES),
        },
    )


@app.get("/api/voices")
async def list_voices() -> list[dict]:
    global VOICE_CACHE

    if VOICE_CACHE is None:
        voices = await edge_tts.list_voices()
        VOICE_CACHE = sorted(voices, key=lambda item: (item["Locale"], item["ShortName"]))

    return VOICE_CACHE


@app.post("/api/generate")
async def generate_voiceover(payload: GenerateRequest) -> dict:
    text = _normalize_script(payload.text)
    if not text:
        raise HTTPException(status_code=400, detail="Script cannot be empty")

    file_id = str(uuid.uuid4())
    file_path = OUTPUT_DIR / f"{file_id}.mp3"

    communicate = edge_tts.Communicate(
        text=text,
        voice=payload.voice,
        rate=_rate_value(payload.rate),
        pitch=_pitch_value(payload.pitch),
        volume=_volume_value(payload.volume),
    )

    try:
        await communicate.save(str(file_path))
    except Exception as exc:  # pragma: no cover - runtime/network dependent
        raise HTTPException(status_code=500, detail=f"Failed to generate audio: {exc}") from exc

    return {
        "file_id": file_id,
        "audio_url": f"/api/audio/{file_id}",
        "download_url": f"/api/download/{file_id}",
    }


@app.get("/api/audio/{file_id}")
async def stream_audio(file_id: str) -> FileResponse:
    path = _audio_path(file_id)
    return FileResponse(path=path, media_type="audio/mpeg")


@app.get("/api/download/{file_id}")
async def download_audio(file_id: str) -> FileResponse:
    path = _audio_path(file_id)
    return FileResponse(path=path, media_type="audio/mpeg", filename=f"voiceover-{file_id[:8]}.mp3")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
