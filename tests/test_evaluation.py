from app.services.evaluation_service import WEIGHTS
from app.services.report_service import outcome


def test_weights_total_one():
    assert abs(sum(WEIGHTS.values()) - 1.0) < 0.001


def test_outcome_bands():
    assert outcome(85) == "Strong"
    assert outcome(70) == "Good foundation"
    assert outcome(55) == "Developing"
    assert outcome(40) == "Needs Improvement"
