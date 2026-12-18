
import os
import base64

from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()


class TextToSpeech:

    def __init__(self):

        api_key = os.getenv("SARVAM_API_KEY")

        if not api_key:
            raise ValueError("SARVAM_API_KEY is not configured.")

        self.client = SarvamAI(
            api_subscription_key=api_key
        )

        self.model = "bulbul:v3"

        self.speakers = {
            "en-IN": "ratan",
            "hi-IN": "shubh",
            "bn-IN": "rehan"
        }

    def synthesize(
        self,
        text: str,
        language_code: str
    ) -> bytes:

        if not text.strip():
            raise ValueError("Text cannot be empty.")

        if language_code not in self.speakers:
            raise ValueError("Unsupported language.")

        if len(text) > 2500:
            raise ValueError("Text exceeds the 2500-character limit.")

        response = self.client.text_to_speech.convert(
            text=text,
            model=self.model,
            language_code=language_code,
            speaker=self.speakers[language_code],
            output_audio_codec="wav"
        )

        audio_bytes = base64.b64decode(
            response.audios[0]
        )

        return audio_bytes
