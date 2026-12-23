import os
import time
from pathlib import Path
from typing import Optional

class TTSService:
    async def speak(self, text: str, lang: str = "en") -> str:
        """Generate speech audio for `text` and return the filename saved under `static/`.

        Tries to use `gtts` (Google Text-to-Speech). Falls back to a small mock
        audio file if `gtts` is not installed.
        """
        output_dir = Path("static")
        output_dir.mkdir(parents=True, exist_ok=True)

        # timestamped filename to avoid collisions
        ts = int(time.time() * 1000)
        output_file = output_dir / f"speech_{ts}.mp3"

        try:
            from gtts import gTTS

            tts = gTTS(text, lang=lang)
            tts.save(str(output_file))
            return output_file.name
        except Exception:
            # If gTTS not available or fails, write a small placeholder file
            # so the API still returns an audio file path. The caller can
            # replace this with a proper provider (ElevenLabs, Azure, etc.).
            placeholder = output_dir / "output_speech_mock.mp3"
            if not placeholder.exists():
                with open(placeholder, "wb") as f:
                    f.write(b"MOCK_AUDIO_CONTENT")
            return placeholder.name


tts_service = TTSService()
