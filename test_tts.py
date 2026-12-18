
from app.infrastructure.text_to_speech import TextToSpeech

tts = TextToSpeech()

text = "নমস্কার! আপনার ঋণের আবেদন সম্পর্কে জানতে আমাদের সঙ্গে যোগাযোগ করুন।"

audio_bytes = tts.synthesize(
    text=text,
    language_code="bn-IN"
)

with open("tts_test_bn.wav", "wb") as audio_file:
    audio_file.write(audio_bytes)

print("Audio generated successfully!")
print("File: tts_test_bn.wav")
