
import os

from dotenv import load_dotenv
from sarvamai import SarvamAI


load_dotenv()


class SpeechToText:

    def __init__(self):

        api_key = os.getenv("SARVAM_API_KEY")

        if not api_key:
            raise ValueError("SARVAM_API_KEY is not configured.")

        self.client = SarvamAI(
            api_subscription_key=api_key
        )

    def transcribe(self, audio_path: str) -> str:

        with open(audio_path, "rb") as audio_file:

            response = self.client.speech_to_text.transcribe(
                file=audio_file,
                model="saaras:v4",
                mode="transcribe"
            )

        return response.transcript.strip()
