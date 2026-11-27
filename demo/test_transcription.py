"""Run with: python demo/test_transcription.py (or python -m demo.test_transcription)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from core.transcription import transcribe

AUDIO_FILE = Path(__file__).resolve().parent.parent / "data" / "sample_audio.mp3"


def main():
    result = transcribe(str(AUDIO_FILE), response_format="text")
    print(result)


if __name__ == "__main__":
    main()
