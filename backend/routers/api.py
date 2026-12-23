from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from services.stt_service import stt_service
from services.tts_service import tts_service
from services.chat_service import chat_service, Message

router = APIRouter()

class TTSRequest(BaseModel):
    text: str

class ChatRequest(BaseModel):
    messages: List[Message]

@router.post("/stt")
async def speech_to_text(audio: Optional[UploadFile] = File(None), text: Optional[str] = Form(None)):
    try:
        # If client performed recognition (text), log it and return it
        if text:
            print(f"Client-side verified speech: {text}")
            return {"text": text}
            
        # Otherwise process audio (if we were doing server-side processing)
        if audio:
            transcript = await stt_service.transcribe(audio)
            return {"text": transcript}
            
        return {"text": "No audio or text provided"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/tts")
async def text_to_speech(request: TTSRequest):
    try:
        audio_path = await tts_service.speak(request.text)
        return {"audio_url": f"/static/{audio_path}"} # Simplified for now
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat")
async def chat(request: ChatRequest):
    try:
        response = await chat_service.get_response(request.messages)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
