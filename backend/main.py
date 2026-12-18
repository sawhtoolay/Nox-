from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
import edge_tts
import tempfile
import os

app = FastAPI()

class TTSRequest(BaseModel):
    text: str
    voice: str = "Normal Male Voice"
    speed: float = Field(default=1.0, ge=0.5, le=2.0)
    language: str = "my-MM"

@app.get("/")
def home():
    return {"status": "NoX Voice Backend is running"}

@app.post("/tts")
async def create_tts(data: TTSRequest):
    if not data.text.strip():
        raise HTTPException(status_code=400, detail="Text is empty")

    styles = {
        "Deep Male Voice": ("-8Hz", "-8%"),
        "Normal Male Voice": ("+0Hz", "+0%"),
        "Cinematic Male Voice": ("-12Hz", "-12%"),
        "Natural Male Voice": ("+2Hz", "+3%")
    }

    pitch, _ = styles.get(
        data.voice,
        ("+0Hz", "+0%")
    )

    speed_percent = round((data.speed - 1.0) * 100)
    rate = f"{speed_percent:+d}%"

    path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".mp3", delete=False
        ) as f:
            path = f.name

        communicate = edge_tts.Communicate(
            data.text,
            "my-MM-ThihaNeural",
            rate=rate,
            pitch=pitch
        )

        await communicate.save(path)

        with open(path, "rb") as f:
            audio = f.read()

        return Response(
            content=audio,
            media_type="audio/mpeg"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if path and os.path.exists(path):
            os.remove(path)
