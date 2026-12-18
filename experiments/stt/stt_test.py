
import argparse
import time
from pathlib import Path

from faster_whisper import WhisperModel
from jiwer import wer


def transcribe_audio(audio_path: str, reference: str | None = None):

    # 1. Load the Whisper model
    print("Loading Faster-Whisper model...")

    model = WhisperModel(
        "small",
        device="cpu",
        compute_type="int8"
    )

    # 2. Start measuring transcription time
    start_time = time.perf_counter()

    # 3. Transcribe the audio
    segments, info = model.transcribe(
        audio_path,
        beam_size=5,
        language=None,
        vad_filter=False,
        condition_on_previous_text=False
    )

    # 4. Collect the transcription segments
    transcribed_text = []

    print("\nTranscription:")
    print("-" * 50)

    for segment in segments:
        text = segment.text.strip()
        transcribed_text.append(text)

        print(f"[{segment.start:.2f}s - {segment.end:.2f}s] {text}")

    # 5. Calculate transcription time
    transcription_time = time.perf_counter() - start_time

    final_text = " ".join(transcribed_text)

    # 6. Display language information
    print("\nLanguage detected:", info.language)
    print("Language probability:", round(info.language_probability, 3))

    # 7. Display final transcript
    print("\nFinal Transcript:")
    print(final_text)

    print("\nTranscription Time:", round(transcription_time, 2), "seconds")

    # 8. Save transcript to a text file
    output_path = Path(audio_path).with_suffix(".txt")
    output_path.write_text(final_text, encoding="utf-8")

    print("Transcript saved to:", output_path)

    # 9. Calculate WER if reference transcript exists
    reference_path = Path(audio_path).with_name(
        Path(audio_path).stem + "_reference.txt"
    )

    if reference_path.exists():

        reference_text = reference_path.read_text(encoding="utf-8")

        error_rate = wer(reference_text, final_text)

        print("\nWord Error Rate:", round(error_rate * 100, 2), "%")

    else:
        print("\nReference transcript not found.")


    # 9. Calculate WER if reference transcript is provided
    if reference:
        error_rate = wer(reference, final_text)

        print("\nWord Error Rate:", round(error_rate * 100, 2), "%")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Speech-to-Text using Faster-Whisper"
    )

    parser.add_argument(
        "audio",
        help="Path to the audio file"
    )

    parser.add_argument(
        "--reference",
        help="Correct reference transcript for WER calculation"
    )

    args = parser.parse_args()

    transcribe_audio(
        audio_path=args.audio,
        reference=args.reference
    )
