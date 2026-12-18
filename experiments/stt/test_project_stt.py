
from app.infrastructure.speech_to_text import SpeechToText

stt = SpeechToText()

audio_path = "experiments/stt/samples/sample_audio.mp3"

text = stt.transcribe(audio_path)

print("\nRecognized Question:")
print(text)
