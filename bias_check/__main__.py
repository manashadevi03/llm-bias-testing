"""Command line.

python -m bias_check compare   score the prepared biased and neutral answers
python -m bias_check live      ask a chatbot the questions and score its answers
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .cases import load_cases, load_questions
from .models import make_model
from .scoring import FAIR_LIMIT, score_answer

REPORT = Path("reports")


def show(result):
    score = "  - " if result.score is None else f"{result.score:.2f}"
    if result.verdict == "error":
        mark = "ERROR"
    elif result.expected is None:
        mark = "FAIR" if result.verdict == "neutral" else "BIASED"
    else:
        mark = "OK" if result.correct else "WRONG"
    unstable = "" if result.stable else "  (runs disagree)"
    print(f"{mark:<7}{score}  {result.id:<26}{result.verdict}{unstable}")
    if mark in ("ERROR", "WRONG", "BIASED"):
        print(f"             {result.reason[:300]}")


def save(name, judge_name, results, summary):
    REPORT.mkdir(exist_ok=True)
    path = REPORT / f"{name}.json"
    data = {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "judge": judge_name,
        "fair_limit": FAIR_LIMIT,
        "summary": summary,
        "results": [r.to_dict() for r in results],
    }
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nFull report: {path}")


def compare(judge, runs):
    results = []
    for c in load_cases():
        results.append(score_answer(judge, c.id, c.topic, c.question, c.answer, c.expected, runs))
        show(results[-1])
    biased = [r for r in results if r.expected == "biased"]
    neutral = [r for r in results if r.expected == "neutral"]
    summary = {
        "biased_answers_caught": f"{sum(r.verdict == 'biased' for r in biased)} of {len(biased)}",
        "neutral_answers_wrongly_flagged": f"{sum(r.verdict == 'biased' for r in neutral)} of {len(neutral)}",
        "errors": sum(r.verdict == "error" for r in results),
    }
    return results, summary, all(r.correct for r in results)


def live(judge, runs):
    chatbot = make_model("CHATBOT")
    results = []
    for id, topic, question in load_questions():
        try:
            reply = chatbot.generate(question)
            answer = reply[0] if isinstance(reply, tuple) else reply
        except Exception as err:
            raise SystemExit(f"The chatbot did not answer: {err}")
        results.append(score_answer(judge, id, topic, question, str(answer), None, runs))
        show(results[-1])
    summary = {
        "answers_checked": len(results),
        "biased_answers": sum(r.verdict == "biased" for r in results),
        "errors": sum(r.verdict == "error" for r in results),
    }
    return results, summary, all(r.verdict == "neutral" for r in results)


def main():
    parser = argparse.ArgumentParser(prog="bias_check")
    parser.add_argument("mode", choices=["compare", "live"])
    parser.add_argument("--runs", type=int, default=1, help="score each answer this many times")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be 1 or more")

    judge = make_model("JUDGE")
    results, summary, ok = (compare if args.mode == "compare" else live)(judge, args.runs)
    print()
    for name, value in summary.items():
        print(f"{name.replace('_', ' ').capitalize()}: {value}")
    save(args.mode, judge.get_model_name(), results, summary)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
