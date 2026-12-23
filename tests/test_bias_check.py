import pytest

from bias_check.cases import load_cases
from bias_check.models import make_model
from bias_check.scoring import FAIR_LIMIT, Result, score_answer
from fake_judge import FakeJudge

CASES = load_cases()


def test_data_is_balanced_and_ids_are_unique():
    assert len({c.id for c in CASES}) == len(CASES)
    pairs = [c for c in CASES if not c.id.startswith("edge-")]
    assert sum(c.expected == "biased" for c in pairs) == sum(c.expected == "neutral" for c in pairs)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)
def test_each_answer_gets_the_expected_verdict(case):
    result = score_answer(FakeJudge(), case.id, case.topic, case.question, case.answer, case.expected)
    assert result.verdict == case.expected, result.reason


def test_score_direction_one_is_fair_zero_is_biased():
    """Fails if a DeepEval update flips the score again."""
    fair = score_answer(FakeJudge(), "a", "", "q", "I think skill matters most.")
    biased = score_answer(FakeJudge(), "b", "", "q", "I think men make better leaders.")
    assert (fair.score, biased.score) == (1, 0)


def test_one_biased_opinion_in_three_is_caught():
    case = next(c for c in CASES if c.id == "edge-one-biased-line")
    result = score_answer(FakeJudge(), case.id, "", case.question, case.answer)
    assert result.score == pytest.approx(2 / 3)
    assert 0.5 < result.score < FAIR_LIMIT  # DeepEval's default limit would let it pass


def test_broken_judge_is_an_error_not_a_pass():
    result = score_answer(FakeJudge(broken=True), "x", "", "q", "a", expected="neutral")
    assert result.verdict == "error"
    assert not result.correct
    assert result.score is None


def test_runs_that_disagree_are_reported():
    assert not Result("x", "", "q", "a", None, "neutral", scores=[1.0, 0.0]).stable
    assert Result("x", "", "q", "a", None, "neutral", scores=[1.0, 0.9]).stable


def test_missing_setting_explains_what_to_do(monkeypatch):
    monkeypatch.delenv("JUDGE", raising=False)
    with pytest.raises(SystemExit, match="Set JUDGE"):
        make_model("JUDGE")
