from datetime import datetime, timezone
from typing import Any
from .models import SessionState, Outcome, FieldValue

MAX_LOAN_INR = 7_500_000
MIN_TENURE_YEARS = 3
MAX_TENURE_YEARS = 15
REQUIRED_FIELDS = [
    "property_type", "ownership", "original_documents", "loan_amount_inr",
    "occupation", "income_mode", "property_market_value_inr", "tenure_years"
]
NEXT_QUESTION = {
    "property_type": "What type of property is it: residential, commercial, or industrial?",
    "ownership": "Is the property solely owned by you, or jointly owned with someone else?",
    "original_documents": "Are the original property documents available for verification?",
    "loan_amount_inr": "How much are you looking to borrow?",
    "occupation": "Are you salaried or self-employed?",
    "income_mode": "Is your income received through a bank account, in cash, or both?",
    "property_market_value_inr": "What is the approximate current market value of the property?",
    "tenure_years": "For how many years would you like to repay the loan?"
}

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def field(state: SessionState, name: str) -> FieldValue:
    return getattr(state.lead, name)

def set_field(state: SessionState, name: str, value: Any, confirmed: bool = True,
              source_text: str | None = None, confidence: float = 1.0) -> SessionState:
    if name not in REQUIRED_FIELDS:
        raise ValueError(f"Unknown field: {name}")
    fv = FieldValue(value=value, confirmed=confirmed, source_text=source_text,
                    confidence=confidence, needs_clarification=(confidence < 0.75))
    setattr(state.lead, name, fv)
    state.updated_at = utc_now()
    return evaluate(state)

def normalize_enum(value: Any) -> str:
    return str(value).strip().lower().replace("-", "_").replace(" ", "_")

def evaluate(state: SessionState) -> SessionState:
    # Route transfer intent before ordinary fresh-loan qualification.
    notes_lower = " ".join(state.notes).lower()
    if any(k in notes_lower for k in ["existing loan", "loan transfer", "reduce emi", "lower emi", "emi reduction"]):
        state.outcome = Outcome.TRANSFER_SPECIALIST
        state.current_stage = "transfer"
        state.next_question = None
        state.updated_at = utc_now()
        return state

    # Hard failures are evaluated as soon as a clear, confirmed answer is supplied.
    p = field(state, "property_type")
    if p.confirmed and normalize_enum(p.value) in {"agricultural", "agriculture", "farm", "farmland"}:
        return finish(state, Outcome.DISQUALIFIED, "Property is agricultural.")

    d = field(state, "original_documents")
    if d.confirmed and normalize_enum(d.value) in {"not_available", "no", "unavailable", "missing"}:
        return finish(state, Outcome.DISQUALIFIED, "Original documents are not available.")

    im = field(state, "income_mode")
    if im.confirmed and normalize_enum(im.value) in {"cash", "cash_only", "only_cash"}:
        return finish(state, Outcome.DISQUALIFIED, "Income is received in cash.")

    amount = field(state, "loan_amount_inr")
    if amount.confirmed:
        try:
            amount_num = int(float(amount.value))
        except (TypeError, ValueError):
            amount.needs_clarification = True
            amount.confirmed = False
            state.outcome = Outcome.NEEDS_CLARIFICATION
            state.next_question = "Please confirm the loan amount in rupees or lakhs."
            return state
        if amount_num > MAX_LOAN_INR:
            amount.value = amount_num
            amount.needs_clarification = True
            state.outcome = Outcome.NEEDS_CLARIFICATION
            state.next_question = "The offer is up to ₹75 lakh. Would you like to proceed with ₹75 lakh?"
            return state
        if amount_num < 1:
            amount.needs_clarification = True
            amount.confirmed = False
            state.outcome = Outcome.NEEDS_CLARIFICATION
            state.next_question = "Please confirm a valid positive loan amount."
            return state

    tenure = field(state, "tenure_years")
    if tenure.confirmed:
        try:
            years = float(tenure.value)
        except (TypeError, ValueError):
            tenure.confirmed = False
            tenure.needs_clarification = True
            state.outcome = Outcome.NEEDS_CLARIFICATION
            state.next_question = "Could you confirm the repayment tenure in years?"
            return state
        if years < MIN_TENURE_YEARS or years > MAX_TENURE_YEARS:
            return finish(state, Outcome.DISQUALIFIED, "Requested tenure is outside 3–15 years.")

    # Do not let field completeness bypass identity and offer consent.
    if not state.identity_verified:
        state.outcome = Outcome.IN_PROGRESS
        state.current_stage = "identity_verification"
        state.next_question = "Verify the intended customer before disclosing the offer or proceeding."
        state.updated_at = utc_now()
        return state
    if not state.offer_presented:
        state.outcome = Outcome.IN_PROGRESS
        state.current_stage = "offer_presentation"
        state.next_question = "Present the approved offer and ask whether the customer wants to continue."
        state.updated_at = utc_now()
        return state

    # Unconfirmed, low-confidence, or unresolved values cannot satisfy the gate.
    for name in REQUIRED_FIELDS:
        fv = field(state, name)
        if fv.needs_clarification or not fv.confirmed or fv.value is None:
            state.outcome = Outcome.NEEDS_CLARIFICATION if fv.needs_clarification else Outcome.IN_PROGRESS
            state.current_stage = "qualification"
            state.next_question = NEXT_QUESTION[name] if not fv.needs_clarification else f"Please clarify your answer about {name.replace('_', ' ')}."
            state.updated_at = utc_now()
            return state

    # Validate categorical values and income rule.
    if normalize_enum(p.value) not in {"residential", "commercial", "industrial"}:
        return finish(state, Outcome.NEEDS_CLARIFICATION, "Property type needs clarification.")
    if normalize_enum(field(state, "ownership").value) not in {"sole", "joint"}:
        return finish(state, Outcome.NEEDS_CLARIFICATION, "Ownership status needs clarification.")
    if normalize_enum(d.value) not in {"available", "yes", "ready", "originals_available"}:
        return finish(state, Outcome.NEEDS_CLARIFICATION, "Document availability needs clarification.")
    if normalize_enum(field(state, "occupation").value) not in {"salaried", "self_employed", "business_owner", "employed"}:
        return finish(state, Outcome.NEEDS_CLARIFICATION, "Occupation needs clarification.")
    if normalize_enum(im.value) not in {"bank", "bank_only", "via_bank"}:
        return finish(state, Outcome.NEEDS_CLARIFICATION, "Income mode needs clarification or bank-received income confirmation.")
    try:
        market_value = float(field(state, "property_market_value_inr").value)
        if market_value <= 0:
            raise ValueError()
    except (TypeError, ValueError):
        return finish(state, Outcome.NEEDS_CLARIFICATION, "Property market value needs clarification.")
    try:
        amount_num = int(float(amount.value))
        tenure_num = float(tenure.value)
    except (TypeError, ValueError):
        return finish(state, Outcome.NEEDS_CLARIFICATION, "Loan amount or tenure needs clarification.")
    if amount_num > MAX_LOAN_INR or not (MIN_TENURE_YEARS <= tenure_num <= MAX_TENURE_YEARS):
        return finish(state, Outcome.DISQUALIFIED, "Loan amount or tenure does not meet offer criteria.")

    state.outcome = Outcome.QUALIFIED
    state.current_stage = "qualified"
    state.next_question = None
    state.updated_at = utc_now()
    return state

def finish(state: SessionState, outcome: Outcome, note: str) -> SessionState:
    state.outcome = outcome
    state.current_stage = outcome.value
    state.next_question = None
    state.notes.append(note)
    state.updated_at = utc_now()
    return state

def accept_maximum(state: SessionState, yes: bool) -> SessionState:
    if not yes:
        return finish(state, Outcome.CUSTOMER_DECLINED, "Customer declined to proceed at ₹75 lakh.")
    set_field(state, "loan_amount_inr", MAX_LOAN_INR, confirmed=True, source_text="Customer accepted maximum ₹75 lakh")
    return evaluate(state)

def add_transfer_intent(state: SessionState, detail: str) -> SessionState:
    state.notes.append(f"Transfer intent: {detail}")
    return evaluate(state)

def request_callback(state: SessionState, preferred_time: str) -> SessionState:
    state.callback_time = preferred_time
    return finish(state, Outcome.CALLBACK, f"Callback requested: {preferred_time}")
