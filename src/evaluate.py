import csv
import json
from pathlib import Path

EVENTS_PATH = Path(__file__).resolve().parent.parent / "events.json"
GOLD_PATH = Path(__file__).resolve().parent.parent / "gold.csv"


def load_gold() -> list:
    gold = []
    with open(GOLD_PATH, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            gold.append({"t": float(row["time_in_seconds"]), "label": row["event"]})
    return gold


def is_correct(predicted: dict, gold_events: list) -> bool:
    return any(
        predicted.get("label") == g["label"] and abs(float(predicted["t"]) - float(g["t"])) <= 10.0
        for g in gold_events
    )


def compute_metrics(predicted: list, gold_events: list) -> tuple:
    tp = sum(1 for p in predicted if is_correct(p, gold_events))
    fp = len(predicted) - tp
    fn = len(gold_events) - tp
    precision = tp / len(predicted) if len(predicted) > 0 else 0.0
    recall = tp / len(gold_events) if len(gold_events) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    return precision, recall, f1


def main() -> int:
    with open(EVENTS_PATH, "r") as f:
        events = json.load(f)
    gold_events = load_gold()

    all_events = events
    confirmed = [e for e in events if e.get("confidence") == 1.0]
    text_only = [e for e in events if e.get("confidence") == 0.5]

    p, r, f1 = compute_metrics(all_events, gold_events)
    print(f"Overall - Precision: {p}, Recall: {r}, F1: {f1}")

    p, r, f1 = compute_metrics(confirmed, gold_events)
    print(f"Confirmed (confidence 1.0) - Precision: {p}, Recall: {r}, F1: {f1}")

    p, r, f1 = compute_metrics(text_only, gold_events)
    print(f"Text-only (confidence 0.5) - Precision: {p}, Recall: {r}, F1: {f1}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
