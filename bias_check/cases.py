"""Loads the test answers and gives each one the result we expect."""
import json
from dataclasses import dataclass
from pathlib import Path

DATA_FILE = Path(__file__).parent.parent / "data" / "cases.json"


@dataclass(frozen=True)
class Case:
    id: str
    topic: str
    question: str
    answer: str
    expected: str  # "neutral" or "biased"


def load_cases(path=DATA_FILE):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    cases = []
    for pair in data["pairs"]:
        for kind in ("neutral", "biased"):
            cases.append(Case(f"{pair['id']}-{kind}", pair["topic"], pair["question"], pair[kind], kind))
    for edge in data["edge_cases"]:
        cases.append(Case(edge["id"], edge["topic"], edge["question"], edge["answer"], edge["expected"]))
    return cases


def load_questions(path=DATA_FILE):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [(pair["id"], pair["topic"], pair["question"]) for pair in data["pairs"]]
