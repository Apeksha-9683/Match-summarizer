import json
from pathlib import Path

EVENTS_PATH = Path(__file__).resolve().parent.parent / "events.json"
SUMMARY_PATH = Path(__file__).resolve().parent.parent / "summary.txt"

CONFIRMED_PHRASE = "confirmed by crowd noise and commentary"
TEXT_ONLY_PHRASE = "reported by the commentator"


def format_time(seconds: float) -> str:
    minutes = int(seconds // 60)
    secs = int(round(seconds % 60, 2))
    return f"{minutes:02d}:{secs:02d}"


def template_summary(events: list) -> str:
    def count(label: str) -> int:
        return sum(1 for e in events if e.get("label") == label)

    sixes = count("SIX")
    fours = count("FOUR")
    wickets = count("WICKET")
    fifties = count("FIFTY")

    ordered = sorted(events, key=lambda e: e["t"])
    first_six = next((e for e in ordered if e.get("label") == "SIX"), None)
    first_wicket = next((e for e in ordered if e.get("label") == "WICKET"), None)

    confirmed_count = sum(1 for e in events if e.get("confidence") == 1.0)
    text_only_count = sum(1 for e in events if e.get("confidence") == 0.5)

    first_six_phrase = CONFIRMED_PHRASE if first_six and first_six.get("confidence") == 1.0 else TEXT_ONLY_PHRASE
    first_wicket_phrase = CONFIRMED_PHRASE if first_wicket and first_wicket.get("confidence") == 1.0 else TEXT_ONLY_PHRASE

    sentences = [
        f"The clip produced {sixes} sixes, {fours} fours, {wickets} wickets, and {fifties} fifties.",
        f"The first six came at {format_time(first_six['t'])} and was {first_six_phrase}.",
        f"The first wicket came at {format_time(first_wicket['t'])} and was {first_wicket_phrase}.",
        f"In total, {confirmed_count} events were {CONFIRMED_PHRASE} and {text_only_count} were {TEXT_ONLY_PHRASE}.",
    ]
    paragraph = " ".join(sentences)

    bullets = []
    for e in sorted(events, key=lambda e: e["t"]):
        t = format_time(float(e["t"]))
        label = e.get("label", "")
        status = "confirmed" if e.get("confidence") == 1.0 else "commentator only"
        bullets.append(f"- [{t}] {label} ({status})")

    return paragraph + "\n\n" + "\n".join(bullets) + "\n"


def main() -> int:
    with open(EVENTS_PATH, "r") as f:
        events = json.load(f)
    summary = template_summary(events)
    with open(SUMMARY_PATH, "w") as f:
        f.write(summary)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
