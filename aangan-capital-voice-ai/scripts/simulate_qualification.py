from datetime import datetime, timezone
from app.models import SessionState
from app.rules import set_field, evaluate

state = SessionState(
    session_id="demo-valid-001",
    customer_name="Demo Customer",
    identity_verified=True,
    offer_presented=True,
    created_at=datetime.now(timezone.utc).isoformat(),
    updated_at=datetime.now(timezone.utc).isoformat()
)
answers = {
    "property_type": "residential",
    "ownership": "joint",
    "original_documents": "available",
    "loan_amount_inr": 4500000,
    "occupation": "self_employed",
    "income_mode": "bank",
    "property_market_value_inr": 9000000,
    "tenure_years": 10,
}
for name, value in answers.items():
    set_field(state, name, value, confirmed=True, source_text=f"demo answer: {value}")
print(state.model_dump_json(indent=2))
