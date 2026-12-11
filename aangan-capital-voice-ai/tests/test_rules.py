from datetime import datetime, timezone
import pytest
from app.models import SessionState, Outcome
from app.rules import set_field, evaluate, accept_maximum, add_transfer_intent, request_callback

def new_state():
    now = datetime.now(timezone.utc).isoformat()
    return SessionState(session_id="test", identity_verified=True, offer_presented=True,
                        created_at=now, updated_at=now)

def fill_valid(s):
    answers = {
        "property_type": "residential", "ownership": "joint",
        "original_documents": "available", "loan_amount_inr": 5000000,
        "occupation": "salaried", "income_mode": "bank",
        "property_market_value_inr": 10000000, "tenure_years": 10
    }
    for k, v in answers.items():
        set_field(s, k, v, True, str(v))
    return evaluate(s)

def test_valid_qualifies():
    assert fill_valid(new_state()).outcome == Outcome.QUALIFIED

@pytest.mark.parametrize("p", ["agricultural", "agriculture", "farm"])
def test_agricultural_disqualifies(p):
    s = new_state()
    set_field(s, "property_type", p)
    assert s.outcome == Outcome.DISQUALIFIED

def test_documents_missing_disqualifies():
    s = new_state()
    set_field(s, "original_documents", "not_available")
    assert s.outcome == Outcome.DISQUALIFIED

def test_cash_only_disqualifies():
    s = new_state()
    set_field(s, "income_mode", "cash")
    assert s.outcome == Outcome.DISQUALIFIED

@pytest.mark.parametrize("occupation", ["salaried", "self_employed"])
def test_both_occupations_accepted(occupation):
    s = new_state()
    set_field(s, "occupation", occupation)
    fill_valid(s)
    assert s.outcome == Outcome.QUALIFIED

@pytest.mark.parametrize("ownership", ["sole", "joint"])
def test_both_ownership_types_accepted(ownership):
    s = new_state()
    set_field(s, "ownership", ownership)
    fill_valid(s)
    assert s.outcome == Outcome.QUALIFIED

@pytest.mark.parametrize("amount", [1, 7500000])
def test_amount_in_range(amount):
    s = new_state()
    set_field(s, "loan_amount_inr", amount)
    fill_valid(s)
    assert s.outcome == Outcome.QUALIFIED

def test_over_75_lakh_requests_confirmation():
    s = new_state()
    set_field(s, "loan_amount_inr", 9000000)
    assert s.outcome == Outcome.NEEDS_CLARIFICATION
    assert "₹75 lakh" in s.next_question

def test_accept_maximum():
    s = new_state()
    set_field(s, "loan_amount_inr", 9000000)
    accept_maximum(s, True)
    fill_valid(s)
    assert s.outcome == Outcome.QUALIFIED

def test_decline_maximum():
    s = new_state()
    set_field(s, "loan_amount_inr", 9000000)
    accept_maximum(s, False)
    assert s.outcome == Outcome.CUSTOMER_DECLINED

@pytest.mark.parametrize("tenure", [3, 15])
def test_tenure_boundary_qualifies(tenure):
    s = new_state()
    set_field(s, "tenure_years", tenure)
    fill_valid(s)
    assert s.outcome == Outcome.QUALIFIED

@pytest.mark.parametrize("tenure", [2, 16, 20])
def test_tenure_outside_disqualifies(tenure):
    s = new_state()
    set_field(s, "tenure_years", tenure)
    assert s.outcome == Outcome.DISQUALIFIED

def test_transfer_intent_routes():
    s = new_state()
    add_transfer_intent(s, "Customer already has existing loan and wants EMI reduction")
    assert s.outcome == Outcome.TRANSFER_SPECIALIST

def test_callback_routes():
    s = new_state()
    request_callback(s, "Tomorrow at 11 AM")
    assert s.outcome == Outcome.CALLBACK
    assert s.callback_time == "Tomorrow at 11 AM"

def test_incomplete_does_not_qualify():
    s = new_state()
    set_field(s, "property_type", "residential")
    assert s.outcome != Outcome.QUALIFIED

def test_low_confidence_needs_clarification():
    s = new_state()
    set_field(s, "property_type", "residential", confidence=0.5)
    assert s.outcome == Outcome.NEEDS_CLARIFICATION

def test_market_value_is_captured_but_no_threshold():
    s = new_state()
    fill_valid(s)
    assert s.outcome == Outcome.QUALIFIED
    s2 = new_state()
    set_field(s2, "property_market_value_inr", 1000)
    fill_valid(s2)
    assert s2.outcome == Outcome.QUALIFIED

def test_mixed_income_requires_clarification_not_auto_qualification():
    s = new_state()
    set_field(s, "income_mode", "mixed")
    fill_valid(s)
    set_field(s, "income_mode", "mixed")
    assert s.outcome == Outcome.NEEDS_CLARIFICATION

def test_identity_and_offer_are_required_for_final_qualification():
    s = new_state()
    s.identity_verified = False
    s.offer_presented = False
    fill_valid(s)
    assert s.outcome == Outcome.IN_PROGRESS
    assert s.current_stage == "identity_verification"

def test_numeric_amount_invalid_needs_clarification():
    s = new_state()
    set_field(s, "loan_amount_inr", "fifteen lakhs")
    assert s.outcome == Outcome.NEEDS_CLARIFICATION

def test_out_of_order_answers_still_qualify():
    s = new_state()
    set_field(s, "tenure_years", 10)
    set_field(s, "property_market_value_inr", 12000000)
    set_field(s, "ownership", "sole")
    fill_valid(s)
    assert s.outcome == Outcome.QUALIFIED
