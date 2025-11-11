from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import re
from youtube_transcript_api import YouTubeTranscriptApi # youtube-transcript-api==0.6.1

def s2hhmmss(s: float) -> str:
s = int(s)
h = s // 3600
m = (s % 3600) // 60
sec = s % 60
return f"{h:02d}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"

class Segment(BaseModel):
start: float
end: float
text: str

class TranscriptResponse(BaseModel):
title: Optional[str] = None
duration: Optional[str] = None
segments: List[Segment]
text_full: str

app = FastAPI(
title="Transcript API",
version="1.0.0",
docs_url="/docs",
redoc_url=None,
openapi_url="/openapi.json"
)

app.add_middleware(
CORSMiddleware,
allow_origins=[""],
allow_methods=[""],
allow_headers=["*"],
)

@app.get("/")
def root():
return {"ok": True, "service": "transcript-api"}

@app.get("/health")
def health():
return {"status": "ok"}

@app.get("/transcript", response_model=TranscriptResponse)
def transcript(url: str):
m = re.search(r"[?&]v=([^&]+)", url) or re.search(r"youtu.be/([^?&/]+)", url)
if not m:
raise HTTPException(status_code=400, detail="Cannot parse video id")
video_id = m.group(1)
try:
transcripts = YouTubeTranscriptApi.list_transcripts(video_id)
tr = None
try:
tr = transcripts.find_manually_created_transcript(['en', 'en-US', 'en-GB'])
except:
tr = None
if tr is None:
try:
tr = transcripts.find_generated_transcript(['en', 'en-US', 'en-GB'])
except:
tr = None
if tr is None:
raise HTTPException(status_code=404, detail="No English transcript (manual or auto)")
raw = tr.fetch()
segments = [{"start": r["start"], "end": r["start"] + r["duration"], "text": r["text"]} for r in raw]
text_full = "\n".join([f"[{s2hhmmss(s['start'])}] {s['text']}" for s in segments])
return JSONResponse({"title": None, "duration": None, "segments": segments, "text_full": text_full})
except HTTPException:
raise
except Exception as e:
raise HTTPException(status_code=500, detail=str(e))
