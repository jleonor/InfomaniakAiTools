"""Run with: python -m demo.test_llm"""
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from core.llm import chat

PROMPT_FILE = Path(__file__).resolve().parent.parent / "data" / "sample_prompt.txt"


def main():
    prompt = PROMPT_FILE.read_text(encoding="utf-8").strip()
    result = chat([{"role": "user", "content": prompt}])
    print(result["choices"][0]["message"]["content"])


if __name__ == "__main__":
    main()
