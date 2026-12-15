"""Command line demo. Runs with no pip install at all.

Usage: python3 backend/scripts/demo.py [examples/sample.json]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core import check_answer  # noqa: E402

DEFAULT = {
    "answer": (
        "The ferry leaves every 45 minutes and an adult return ticket "
        "costs 18 dollars. Children travel free on weekends. "
        "The crossing takes two hours in rough weather."
    ),
    "sources": [{
        "title": "Harbour timetable",
        "text": ("The ferry to the island leaves the harbour every 45 "
                 "minutes. A return ticket costs 18 dollars for adults "
                 "and 9 dollars for children."),
    }],
}


def main() -> None:
    payload = DEFAULT
    if len(sys.argv) > 1:
        payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    result = check_answer(payload["answer"], payload["sources"])
    print(f"Groundedness: {result['groundedness']}%  "
          f"{result['counts']}")
    for claim in result["claims"]:
        print(f"\n[{claim['verdict'].upper()} {claim['score']:.2f}] "
              f"{claim['claim']}")
        print(f"  evidence ({claim['evidence_doc']}): {claim['evidence']}")
        print(f"  why: {claim['reason']}")


if __name__ == "__main__":
    main()
