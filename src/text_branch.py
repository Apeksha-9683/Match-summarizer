import argparse
import json
import re
import sys
from pathlib import Path

import whisper

TRANSCRIPT_PATH = Path(__file__).resolve().parent.parent / "transcript.json"
KEYWORD_EVENTS_PATH = Path(__file__).resolve().parent.parent / "keyword_events.json"
INITIAL_PROMPT = "Cricket commentary. Wicket, boundary, four, six, lbw, caught, bowled, run out, over, fifty."

PATTERNS = {
    "WICKET": re.compile(
        r"\b(wicket|bowled|lbw|caught|stumped|run out|that's out|gone|dismissed)\b",
        re.IGNORECASE,
    ),
    "SIX": re.compile(
        r"\b(six|sixer|maximum|into the stands|over the ropes|that's got to go|all the way)\b",
        re.IGNORECASE,
    ),
    "FOUR": re.compile(
        r"\b(four|boundary|races away|to the fence|finds the gap)\b",
        re.IGNORECASE,
    ),
    "FIFTY": re.compile(r"\b(fifty|half century|50)\b", re.IGNORECASE),
}

GUARD = re.compile(
    r"\b(not out|dropped|miss(?:ed|es)?|no ball|free hit|review|checking|four over|six ball|needs four|needs six)\b",
    re.IGNORECASE,
)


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


def keyword_events(segments: list) -> list:
    events = []
    for segment in segments:
        text = segment.get("text", "")
        if GUARD.search(text):
            continue
        for label, pattern in PATTERNS.items():
            if pattern.search(text):
                events.append(
                    {
                        "t": segment["start"],
                        "label": label,
                        "src": "text",
                        "text": text,
                    }
                )
    return events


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
    parser.add_argument(
        "--events",
        action="store_true",
        help="Run keyword event detection on transcript.json",
    )
    args = parser.parse_args()

    if args.events:
        if not TRANSCRIPT_PATH.exists():
            print(f"No transcript found at {TRANSCRIPT_PATH}. Run transcription first.", file=sys.stderr)
            return 1
        with open(TRANSCRIPT_PATH, "r") as f:
            segments = json.load(f)
        events = keyword_events(segments)
        with open(KEYWORD_EVENTS_PATH, "w") as f:
            json.dump(events, f, indent=2)
        for event in events:
            print(f"{event['t']} - {event['label']}: {event['text']}")
        return 0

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
