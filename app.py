import argparse
import os
import subprocess
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
import requests
import random
import re
import ast
import operator as op


# safe eval for simple arithmetic expressions
ALLOWED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
    ast.USub: op.neg,
}


def safe_eval(node):
    if isinstance(node, ast.Num):
        return node.n
    if isinstance(node, ast.BinOp):
        left = safe_eval(node.left)
        right = safe_eval(node.right)
        oper = ALLOWED_OPERATORS.get(type(node.op))
        if oper is None:
            raise ValueError('Operator not allowed')
        return oper(left, right)
    if isinstance(node, ast.UnaryOp):
        operand = safe_eval(node.operand)
        oper = ALLOWED_OPERATORS.get(type(node.op))
        if oper is None:
            raise ValueError('Operator not allowed')
        return oper(operand)
    raise ValueError('Expression not allowed')


def query_wikipedia(query_text: str) -> Optional[str]:
    try:
        resp = requests.get(
            'https://en.wikipedia.org/w/api.php',
            params={
                'action': 'query',
                'list': 'search',
                'srsearch': query_text,
                'format': 'json',
                'utf8': 1,
                'srlimit': 3,
            },
            timeout=10,
        )
        data = resp.json()
        hits = data.get('query', {}).get('search', [])
        if not hits:
            return None
        title = hits[0].get('title')
        if not title:
            return None
        page_resp = requests.get(
            'https://en.wikipedia.org/w/api.php',
            params={
                'action': 'query',
                'prop': 'extracts',
                'exintro': 1,
                'explaintext': 1,
                'titles': title,
                'format': 'json',
                'utf8': 1,
            },
            timeout=10,
        )
        page_data = page_resp.json()
        pages = page_data.get('query', {}).get('pages', {})
        for page in pages.values():
            extract = page.get('extract', '')
            if extract:
                return f'Wikipedia ({title}): {extract}'
    except Exception:
        return None
    return None


def query_duckduckgo(query_text: str) -> Optional[str]:
    try:
        resp = requests.get(
            'https://api.duckduckgo.com/',
            params={
                'q': query_text,
                'format': 'json',
                'no_redirect': 1,
                't': 'voicebridge',
            },
            timeout=10,
        )
        data = resp.json()
        abstract = data.get('AbstractText')
        if abstract:
            return f'DuckDuckGo: {abstract}'
    except Exception:
        return None
    return None


def fallback_chat_response(message: str) -> Optional[str]:
    lower = message.lower()
    if 'natural pace' in lower or 'pace in pune' in lower or 'natural pace in pune' in lower:
        return (
            'Pune is a city in Maharashtra known for a calmer pace than Mumbai. ' 
            'The natural pace in Pune is moderate — people move with purpose, but life feels relaxed, ' 
            'especially in the evenings and around the university areas.'
        )
    if 'pune' in lower and 'weather' in lower:
        return (
            'Pune generally has mild weather compared to coastal cities. ' 
            'It is warm during the day, cooler in the mornings and evenings, and the monsoon is from June to September.'
        )
    if 'hello' in lower or 'hi' in lower or 'hey' in lower:
        return 'Hello! I am VoiceBridge assistant. Ask me anything about speech, transcripts, or general questions.'
    if any(word in lower for word in ['what is', 'who is', 'where is', 'how to', 'how are', 'why is', 'when is']):
        return (
            'I can help answer basic questions. For broader general knowledge, set an OPENAI_API_KEY in .env ' 
            'and restart the server so I can use an AI model to answer like ChatGPT.'
        )
    if 'give me' in lower and ('number' in lower or 'integer' in lower or 'intiger' in lower or 'no' in lower):
        return str(random.randint(0, 1000))
    if 'deep learning' in lower:
        return (
            'Deep learning is a type of machine learning that uses multi-layer neural networks. '
            'It learns patterns from large datasets and is commonly used for speech recognition, '
            'image classification, natural language processing, and meeting transcription.'
        )
    return None

load_dotenv()
from backend.services.tts_service import tts_service
from typing import Optional

BASE_DIR = Path(__file__).resolve().parent
try:
    import imageio_ffmpeg

    bundled_ffmpeg = Path(imageio_ffmpeg.get_ffmpeg_exe())
    if bundled_ffmpeg.exists():
        os.environ["PATH"] = str(bundled_ffmpeg.parent) + os.pathsep + os.environ.get("PATH", "")
        os.environ["FFMPEG_BINARY"] = str(bundled_ffmpeg)
except Exception:
    FFMPEG_DIR = BASE_DIR / "tools" / "ffmpeg-temp" / "ffmpeg-master-latest-win64-gpl" / "bin"
    if FFMPEG_DIR.exists():
        os.environ["PATH"] = str(FFMPEG_DIR) + os.pathsep + os.environ.get("PATH", "")
        os.environ["FFMPEG_BINARY"] = str(FFMPEG_DIR / "ffmpeg.exe")

AUDIO_DIR = BASE_DIR / "audio"
TRANSCRIPTS_DIR = BASE_DIR / "transcripts"
MODELS_DIR = BASE_DIR / "models"

whisper_model = None
speaker_pipeline = None
CHAT_SESSIONS = {}  # session_id -> list of messages (dicts with role/content)

app = FastAPI(title="VoiceBridge Meeting Transcription")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for directory in (AUDIO_DIR, TRANSCRIPTS_DIR, MODELS_DIR):
    directory.mkdir(exist_ok=True)

# Serve generated static files (TTS outputs)
static_dir = BASE_DIR / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


def get_whisper_model(model_name: str = "base"):
    global whisper_model
    if whisper_model is None:
        try:
            import whisper
        except ImportError as exc:
            raise RuntimeError(
                "OpenAI Whisper is not installed in the active Python environment."
            ) from exc
        except OSError as exc:
            raise RuntimeError(
                "Whisper could not load a native dependency. Use Python 3.10-3.12 and reinstall dependencies."
            ) from exc
        whisper_model = whisper.load_model(model_name)
    return whisper_model


def get_speaker_pipeline(token: str):
    global speaker_pipeline
    if speaker_pipeline is None:
        if not token:
            raise ValueError("HUGGINGFACE_TOKEN is required for speaker diarization.")
        try:
            from pyannote.audio import Pipeline
        except ImportError as exc:
            raise RuntimeError(
                "pyannote.audio is required for speaker diarization. "
                "Install it with `pip install pyannote.audio` and try again."
            ) from exc

        speaker_pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization",
            token=token,
        )
    return speaker_pipeline


def transcribe_audio(audio_path: Path, model_name: str = "base") -> dict:
    model = get_whisper_model(model_name)
    try:
        return model.transcribe(str(audio_path), fp16=False)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"Audio conversion failed for {audio_path}: {exc.stderr or exc}. "
            "Ensure ffmpeg is installed and the audio file is valid."
        ) from exc


def diarize_audio(audio_path: Path, token: str):
    pipeline = get_speaker_pipeline(token)
    return pipeline(str(audio_path))


def overlap(start_a: float, end_a: float, start_b: float, end_b: float) -> float:
    return max(0.0, min(end_a, end_b) - max(start_a, start_b))


def assign_speaker_text(transcript_segments: List[dict], diarization) -> str:
    speaker_blocks = []
    for turn, _, speaker in diarization.itertracks(yield_label=True):
        turn_texts = []
        for segment in transcript_segments:
            if overlap(turn.start, turn.end, segment["start"], segment["end"]) > 0:
                turn_texts.append(segment["text"].strip())

        if turn_texts:
            speaker_blocks.append(
                f"{speaker}:\n{ ' '.join(turn_texts) }\n"
            )

    if not speaker_blocks:
        return "No speaker segments aligned with transcript."

    return "\n".join(speaker_blocks)


def save_transcript(name: str, content: str) -> Path:
    output_file = TRANSCRIPTS_DIR / f"{name}.txt"
    output_file.write_text(content, encoding="utf-8")
    return output_file


def list_transcripts():
    files = []
    for p in TRANSCRIPTS_DIR.glob('*.txt'):
        files.append(p.name)
    return sorted(files)


@app.get("/")
def home():
    return RedirectResponse(url="/static/ui.html")


@app.get("/health")
def health():
    return {"status": "ok", "message": "VoiceBridge API is running"}


@app.post("/transcribe")
async def transcribe_endpoint(
    audio: UploadFile = File(...),
    use_diarization: bool = Form(False),
    model_name: str = Form("base"),
):
    audio_path = AUDIO_DIR / audio.filename
    with open(audio_path, "wb") as buffer:
        buffer.write(await audio.read())

    try:
        result = transcribe_audio(audio_path, model_name=model_name)
        transcript_text = result.get("text", "")
        response = {"text": transcript_text, "segments": result.get("segments", [])}

        if use_diarization:
            token = os.getenv("HUGGINGFACE_TOKEN")
            diarization = diarize_audio(audio_path, token)
            speaker_text = assign_speaker_text(result["segments"], diarization)
            response["speaker_transcript"] = speaker_text

        save_transcript(audio_path.stem, transcript_text)
        return response
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/speak")
async def speak_endpoint(
    text: str = Form(...),
    lang: Optional[str] = Form("en"),
):
    try:
        filename = await tts_service.speak(text, lang=lang)
        audio_path = BASE_DIR / "static" / filename
        if not audio_path.exists():
            raise HTTPException(status_code=500, detail="Failed to generate audio")
        return FileResponse(audio_path, media_type="audio/mpeg", filename=filename)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/speak_url")
async def speak_url_endpoint(payload: dict):
    """Accept JSON {"text": "...", "lang": "en"} and return the static URL for generated audio."""
    try:
        text = payload.get("text", "")
        lang = payload.get("lang", "en")
        if not text:
            raise HTTPException(status_code=400, detail="Missing text")

        filename = await tts_service.speak(text, lang=lang)
        tts_url = f"/static/{filename}"
        return {"tts_url": tts_url}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/transcribe_and_speak")
async def transcribe_and_speak(
    audio: UploadFile = File(...),
    lang: Optional[str] = Form("en"),
    model_name: str = Form("base"),
):
    """Accept an uploaded audio file, transcribe it, generate TTS for the
    transcription, and return JSON with the text and a URL to download the audio.
    """
    audio_path = AUDIO_DIR / audio.filename
    with open(audio_path, "wb") as buffer:
        buffer.write(await audio.read())

    try:
        result = transcribe_audio(audio_path, model_name=model_name)
        transcript_text = result.get("text", "")

        # Generate TTS for the transcribed text
        tts_filename = await tts_service.speak(transcript_text, lang=lang)
        tts_url = f"/static/{tts_filename}"

        # Save transcript as well
        save_transcript(audio_path.stem, transcript_text)

        return {"text": transcript_text, "tts_url": tts_url}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post('/chat')
async def chat_endpoint(payload: dict):
    """Simple placeholder chat endpoint. Returns an echo response.

    Expects JSON: {"message": "..."}
    """
    msg = payload.get('message', '') if isinstance(payload, dict) else ''
    if not msg:
        raise HTTPException(status_code=400, detail='Missing message')
    # Quick rule-based handlers for simple requests --------------------
    lower_msg = msg.lower()

    # User asked for an integer/number (tolerate misspellings like 'intiger')
    if re.search(r'\b(give|provide|tell|show|mag|mala|dya)\b', lower_msg) and re.search(r'\b(int(?:eger|iger)?|number|no)\b', lower_msg):
        n = random.randint(0, 1000)
        return {'reply': str(n)}

    # Safe arithmetic: try to evaluate simple math expressions like 'what is 2+2' or 'compute 12 * (3+4)'
    expr_match = re.search(r'([-+0-9*/%.()\s]{3,})$', msg.strip())
    if expr_match:
        expr = expr_match.group(1).strip()
        try:
            node = ast.parse(expr, mode='eval').body
            val = safe_eval(node)
            return {'reply': str(val)}
        except Exception:
            pass

    # If OPENAI_API_KEY is available, use OpenAI Chat API
    openai_key = os.getenv('OPENAI_API_KEY')
    if openai_key and openai_key.strip() in ('', 'your_openai_api_key_here', 'sk-your-real-openai-key'):
        openai_key = None
    session_id = (payload.get('session_id') if isinstance(payload, dict) else None) or payload.get('session') if isinstance(payload, dict) else None
    # normalize session_id
    if not session_id:
        # use a default session key
        session_id = 'default'

    # ensure history list exists
    if session_id not in CHAT_SESSIONS:
        CHAT_SESSIONS[session_id] = []

    # Append user message to session history
    CHAT_SESSIONS[session_id].append({'role': 'user', 'content': msg})

    failure_reason = None
    if openai_key:
        try:
            headers = {
                'Authorization': f'Bearer {openai_key}',
                'Content-Type': 'application/json',
            }
            # build messages: optional system prompt + session history
            system_msg = {'role': 'system', 'content': 'You are a helpful assistant for VoiceBridge. Answer concisely.'}
            # limit history to last 12 messages to keep payload small
            history = CHAT_SESSIONS[session_id][-12:]
            messages_payload = [system_msg] + history
            payload_json = {
                'model': 'gpt-3.5-turbo',
                'messages': messages_payload,
                'max_tokens': 512,
            }
            resp = requests.post('https://api.openai.com/v1/chat/completions', headers=headers, json=payload_json, timeout=20)
            if resp.status_code == 200:
                j = resp.json()
                reply = j['choices'][0]['message']['content'].strip()
                # append assistant message to history
                CHAT_SESSIONS[session_id].append({'role': 'assistant', 'content': reply})
                return {'reply': reply, 'session_id': session_id}
            else:
                failure_reason = f"OpenAI API returned {resp.status_code}: {resp.text}"
        except Exception as exc:
            failure_reason = str(exc)

    # Fallback: search local transcripts for keywords from the message
    try:
        keywords = [w for w in msg.split() if len(w) > 3]
        matches = []
        for p in TRANSCRIPTS_DIR.glob('*.txt'):
            txt = p.read_text(encoding='utf-8')
            lower = txt.lower()
            if any(k.lower() in lower for k in keywords):
                matches.append((p.name, txt[:800]))
        if matches:
            parts = [f"{n}:\n{t}" for n, t in matches]
            reply = 'I found these relevant transcript excerpts:\n\n' + '\n\n'.join(parts)
            CHAT_SESSIONS[session_id].append({'role': 'assistant', 'content': reply})
            return {'reply': reply, 'session_id': session_id}
    except Exception:
        # ignore transcript search errors and continue to other fallbacks
        pass

    # Fallback: local heuristics for simple question answering
    fallback_answer = fallback_chat_response(msg)
    if fallback_answer:
        CHAT_SESSIONS[session_id].append({'role': 'assistant', 'content': fallback_answer})
        return {'reply': fallback_answer, 'session_id': session_id}

    # Fallback: external knowledge lookup via Wikipedia or DuckDuckGo
    try:
        wiki_answer = query_wikipedia(msg)
        if wiki_answer:
            reply = wiki_answer
            CHAT_SESSIONS[session_id].append({'role': 'assistant', 'content': reply})
            return {'reply': reply, 'session_id': session_id}
    except Exception:
        pass

    try:
        ddg_answer = query_duckduckgo(msg)
        if ddg_answer:
            reply = ddg_answer
            CHAT_SESSIONS[session_id].append({'role': 'assistant', 'content': reply})
            return {'reply': reply, 'session_id': session_id}
    except Exception:
        pass

    # Final fallback: echo with optional failure reason
    if failure_reason:
        reply = f"Could not query LLM ({failure_reason}). Echo: {msg}"
        CHAT_SESSIONS[session_id].append({'role': 'assistant', 'content': reply})
        return {'reply': reply, 'session_id': session_id}
    reply = f'Assistant: I received your message: {msg}'
    CHAT_SESSIONS[session_id].append({'role': 'assistant', 'content': reply})
    return {'reply': reply, 'session_id': session_id}


@app.get('/history')
def history_list():
    """Return a JSON list of transcript filenames."""
    files = list_transcripts()
    return {"files": files}


@app.get('/history/{name}')
def history_get(name: str):
    """Return the content of a transcript file by name."""
    path = TRANSCRIPTS_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail='Not found')
    return {"name": name, "text": path.read_text(encoding='utf-8')}


@app.get("/transcripts/{name}")
def get_transcript(name: str):
    path = TRANSCRIPTS_DIR / f"{name}.txt"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Transcript not found.")
    return FileResponse(path, media_type="text/plain")


def run_cli(audio_file: Path, use_diarization: bool, model_name: str, hug_token: Optional[str]):
    print(f"Loading audio: {audio_file}")
    result = transcribe_audio(audio_file, model_name=model_name)
    base_output = save_transcript(audio_file.stem, result.get("text", ""))
    print(f"Transcript saved: {base_output}")

    print("Transcript text:\n")
    print(result.get("text", ""))

    if use_diarization:
        print("Running speaker diarization...")
        try:
            diarization = diarize_audio(audio_file, hug_token)
            speaker_text = assign_speaker_text(result["segments"], diarization)
            combined_output = save_transcript(f"{audio_file.stem}_speaker", speaker_text)
            print(f"Speaker transcript saved: {combined_output}")
            print("\nSpeaker Transcript:\n")
            print(speaker_text)
        except Exception as exc:
            print("Speaker diarization failed, but transcription completed successfully.")
            print(f"Diarization error: {exc}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="VoiceBridge Meeting Transcription")
    parser.add_argument(
        "--audio",
        default="audio/meeting.mp3",
        help="Path to meeting audio file",
    )
    parser.add_argument(
        "--model",
        default="base",
        help="Whisper model name (base, small, medium, large)",
    )
    parser.add_argument(
        "--speaker-diarization",
        action="store_true",
        help="Run speaker diarization after transcription",
    )
    parser.add_argument(
        "--huggingface-token",
        default=os.getenv("HUGGINGFACE_TOKEN"),
        help="Hugging Face token for pyannote speaker diarization",
    )
    args = parser.parse_args()

    audio_file = Path(args.audio)
    if not audio_file.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_file}")

    run_cli(audio_file, args.speaker_diarization, args.model, args.huggingface_token)
