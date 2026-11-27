import argparse
import json
import sys
from pathlib import Path

import whisper

TRANSCRIPT_PATH = Path(__file__).resolve().parent.parent / "transcript.json"
INITIAL_PROMPT = "Cricket commentary. Wicket, boundary, four, six, lbw, caught, bowled, run out, over, fifty."


def transcribe(wav_path: str, model_size: str = "small") -> list[dict]:
    model = whisper.load_model(model_size)
    result = model.transcribe(
        wav_path,
        language="en",
        fp16=False,
        condition_on_previous_text=False,
        initial_prompt=INITIAL_PROMPT,
    )
    return [
        {"start": segment["start"], "end": segment["end"], "text": segment["text"]}
        for segment in result["segments"]
    ]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Transcribe audio into timestamped segments and cache to transcript.json"
    )
    parser.add_argument(
        "wav",
        nargs="?",
        default="audio.wav",
        help="Path to the wav file (default: audio.wav)",
    )
    args = parser.parse_args()

    if TRANSCRIPT_PATH.exists():
        with open(TRANSCRIPT_PATH, "r") as f:
            segments = json.load(f)
        print(f"Loaded transcript from {TRANSCRIPT_PATH}")
    else:
        segments = transcribe(args.wav)
        with open(TRANSCRIPT_PATH, "w") as f:
            json.dump(segments, f, indent=2)

    for segment in segments[:10]:
        print(segment)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
