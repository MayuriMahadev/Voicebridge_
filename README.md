# Voicebridge

## Project Structure
- `backend/`: FastAPI Python backend
- `frontend/`: Expo React Native frontend

## Prerequisites
- Python 3.8+
- Node.js & npm
- VS Code (recommended)

## Setup & Run Instructions

### 1. Backend Setup
1. Open a terminal.
2. Navigate to the backend directory:
   ```powershell
   cd backend
   ```
3. Create a virtual environment (if not already created):
   ```powershell
   python -m venv .venv
   ```
4. Activate the virtual environment:
   ```powershell
   .venv\Scripts\activate
   ```
5. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
6. Copy the env example and add your API key:
   ```powershell
   copy .env.example .env
   ```
   Then set `OPENAI_API_KEY` in `backend\.env`.
7. Start the server:
   ```powershell
   uvicorn main:app --reload
   ```
   The backend will be running at `http://127.0.0.1:8000`. API docs at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup
1. Open a new terminal.
2. Navigate to the frontend directory:
   ```powershell
   cd frontend
   ```
3. Install dependencies:
   ```powershell
   npm install
   ```
4. Start the application:
   ```powershell
   npx expo start
   ```
   - Press `a` for Android (requires Emulator or connected device).
   - Press `w` for Web.
   - Scan the QR code with the Expo Go app for physical device.

### 3. VoiceBridge Meeting Transcription Project
1. From the root directory, install the meeting transcription dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
2. Copy the env example to create a local env file:
   ```powershell
   copy .env.example .env
   ```
3. Add your tokens to `.env`:
   ```text
   HUGGINGFACE_TOKEN=your_huggingface_token_here
   OPENAI_API_KEY=your_openai_api_key_here
   ```
7. Add your meeting recording to `audio/meeting.mp3`.
8. Run the transcription script:
   ```powershell
   python app.py --audio audio/meeting.mp3 --speaker-diarization
   ```
   If you do not have a valid Hugging Face token, run:
   ```powershell
   python app.py --audio audio/meeting.mp3
   ```

Or run the helper script from the project root:
```powershell
.\run_voicebridge.ps1
```
   The helper script will automatically run transcription only when no valid `HUGGINGFACE_TOKEN` is configured.

9. The transcript files will be saved in the `transcripts/` directory.

### 4. New: Transcribe then speak (STT -> TTS)

The backend exposes a combined endpoint that transcribes an uploaded audio file and returns a URL to download synthesized speech of the transcription.

Endpoint: `POST /transcribe_and_speak`
- Form fields:
   - `audio`: file upload (multipart/form-data)
   - `lang` (optional): language code for TTS, default `en`
   - `model_name` (optional): whisper model name, default `base`

Example using `curl`:
```bash
curl -X POST "http://127.0.0.1:8000/transcribe_and_speak" \
   -F "audio=@audio/meeting.mp3" \
   -F "lang=en"
```

Response JSON:
```json
{ "text": "transcribed text...", "tts_url": "/static/speech_123456789.mp3" }
```

Download the generated audio by visiting `http://127.0.0.1:8000/static/<filename>` or use the provided `tts_url`.

### Project structure
- `app.py`: transcription + speaker diarization script and FastAPI app
- `audio/`: place meeting recordings here
- `transcripts/`: generated transcript files
- `models/`: local model storage
- `requirements.txt`: root dependencies for VoiceBridge meeting transcription
