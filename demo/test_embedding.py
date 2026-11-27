"""Run with: python demo/test_embedding.py (or python -m demo.test_embedding)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from core.embeddings import embed

TEXT_FILE = Path(__file__).resolve().parent.parent / "data" / "sample_text.txt"


def main():
    text = TEXT_FILE.read_text(encoding="utf-8").strip()
    result = embed(text)
    vector = result["data"][0]["embedding"]
    print(f"model: {result['model']}")
    print(f"dimensions: {len(vector)}")
    print(f"usage: {result['usage']}")


if __name__ == "__main__":
    main()
