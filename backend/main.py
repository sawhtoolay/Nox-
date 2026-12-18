from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts
import tempfile
import os

app = FastAPI()

class TTSRequest(BaseModel):
    text: str
    voice: str = "Deep Male"
    language: str = "my-MM"

@app.get("/")
def home():
    return {"status": "NoX Voice Backend is running"}

@app.post("/tts")
async def create_tts(data: TTSRequest):
    if not data.text.strip():
        raise HTTPException(status_code=400, detail="Text is empty")

    voice = "my-MM-ThihaNeural"

    try:
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            path = f.name

        communicate = edge_tts.Communicate(data.text, voice)
        await communicate.save(path)

        with open(path, "rb") as f:
            audio = f.read()

        os.remove(path)

        return Response(content=audio, media_type="audio/mpeg")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
