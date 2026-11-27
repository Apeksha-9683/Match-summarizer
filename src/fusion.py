import argparse
import json
from pathlib import Path

from audio_branch import excitement_curve, excitement_peaks

KEYWORD_EVENTS_PATH = Path(__file__).resolve().parent.parent / "keyword_events.json"
EVENTS_PATH = Path(__file__).resolve().parent.parent / "events.json"


def fuse(audio_peaks: list, kw_events: list, window: float = 15) -> list:
    items = []
    for peak in audio_peaks:
        items.append({"t": float(peak), "label": "HIGHLIGHT", "src": "audio"})
    for event in kw_events:
        items.append({"t": float(event["t"]), "label": event["label"], "src": event["src"]})
    items.sort(key=lambda i: i["t"])
    clusters = []
    current = []
    prev_t = None
    for item in items:
        if current and item["t"] - prev_t > window:
            clusters.append(current)
            current = []
        current.append(item)
        prev_t = item["t"]
    if current:
        clusters.append(current)
    events = []
    for cluster in clusters:
        sources = {item["src"] for item in cluster}
        kw_items = [item for item in cluster if item["src"] == "text"]
        if "audio" not in sources or not kw_items:
            continue
        label = min(kw_items, key=lambda i: i["t"])["label"]
        events.append(
            {
                "t": cluster[0]["t"],
                "label": label,
                "confidence": len(sources) / 2,
                "sources": sorted(sources),
            }
        )
    return events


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
    for event in events:
        print(event)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
