import argparse
import json
from pathlib import Path

from audio_branch import excitement_curve, excitement_peaks

KEYWORD_EVENTS_PATH = Path(__file__).resolve().parent.parent / "keyword_events.json"
EVENTS_PATH = Path(__file__).resolve().parent.parent / "events.json"


def fuse(audio_peaks: list, kw_events: list, window: float = 15) -> list:
    events = []
    for event in kw_events:
        t = float(event["t"])
        label = event["label"]
        confirmed = any(t - 5.0 <= float(peak) <= t + 20.0 for peak in audio_peaks)
        events.append(
            {
                "t": t,
                "label": label,
                "confidence": 1.0 if confirmed else 0.5,
                "sources": ["audio", "text"] if confirmed else ["text"],
            }
        )
    merged = []
    last_by_label = {}
    for event in sorted(events, key=lambda e: e["t"]):
        prev = last_by_label.get(event["label"])
        if prev is not None and event["t"] - prev["t"] <= 20:
            continue
        merged.append(event)
        last_by_label[event["label"]] = event
    return merged


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fuse audio excitement peaks with keyword events"
    )
    parser.add_argument(
        "wav",
        nargs="?",
        default="audio.wav",
        help="Path to the wav file (default: audio.wav)",
    )
    args = parser.parse_args()

    with open(KEYWORD_EVENTS_PATH, "r") as f:
        kw_events = json.load(f)
    z = excitement_curve(args.wav)
    peaks = excitement_peaks(z, thr=1.2, min_gap_s=10)
    events = fuse(peaks, kw_events, window=15)
    with open(EVENTS_PATH, "w") as f:
        json.dump(events, f, indent=2)
    confirmed = [e for e in events if e["sources"] == ["audio", "text"]]
    text_only = [e for e in events if e["sources"] == ["text"]]
    print(f"Confirmed events: {len(confirmed)}")
    print(f"Text-only events: {len(text_only)}")
    for event in events:
        print(event)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
