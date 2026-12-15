"""Score the engine on the labelled benchmark and save results.json."""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core import check_answer  # noqa: E402

LABELS = ("supported", "partial", "unsupported")


def main() -> None:
    data_path = Path(__file__).resolve().parents[1] / "data" / "benchmark.json"
    rows = json.loads(data_path.read_text(encoding="utf-8"))
    confusion = {label: Counter() for label in LABELS}
    mistakes = []
    for row in rows:
        result = check_answer(row["claim"],
                              [{"title": "Benchmark", "text": row["source"]}])
        predicted = result["claims"][0]["verdict"]
        confusion[row["label"]][predicted] += 1
        if predicted != row["label"]:
            mistakes.append({"id": row["id"], "label": row["label"],
                             "predicted": predicted,
                             "score": result["claims"][0]["score"]})
    correct = sum(confusion[label][label] for label in LABELS)
    per_label = {}
    for label in LABELS:
        total = sum(confusion[label].values())
        per_label[label] = {
            "correct": confusion[label][label], "total": total,
            "recall": round(confusion[label][label] / total, 4) if total else 0,
        }
    report = {
        "claims": len(rows), "correct": correct,
        "accuracy": round(correct / len(rows), 4),
        "per_label": per_label,
        "confusion": {k: dict(v) for k, v in confusion.items()},
        "mistakes": mistakes,
        "note": "Hand written synthetic benchmark. Claims were written for "
                "this project, so the score measures this set only.",
    }
    out = Path(__file__).resolve().parents[2] / "results.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
