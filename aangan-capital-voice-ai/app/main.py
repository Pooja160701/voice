
from uuid import uuid4
from datetime import datetime, timezone
from .bolna_webhook import router as bolna_router
from fastapi import FastAPI, HTTPException

from .models import (
    CreateSessionRequest,
    FieldUpdateRequest,
    UtteranceRequest,
    CallbackRequest,
    BolnaLeadRequest,
)

from .rules import (
    set_field,
    evaluate,
    add_transfer_intent,
    request_callback,
    REQUIRED_FIELDS,
)

from . import store


app = FastAPI(
    title="Aangan Capital LAP Voice AI",
    version="1.0.0",
    description=(
        "Voice AI lead qualification, "
        "preliminary eligibility engine, "
        "and callback management prototype."
    ),
)

app.include_router(bolna_router)

# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": app.title,
    }


# --------------------------------------------------
# CREATE SESSION
# --------------------------------------------------

@app.post("/sessions")
def create_session(req: CreateSessionRequest):

    from .models import SessionState
    from .rules import utc_now

    now = utc_now()

    state = SessionState(
        session_id=str(uuid4()),
        customer_name=req.customer_name,
        language_to_speak=req.language_to_speak,
        agent_name=req.agent_name,
        agent_gender=req.agent_gender,
        created_at=now,
        updated_at=now,
    )

    return store.save(state)


# --------------------------------------------------
# SESSION HELPER
# --------------------------------------------------

def get_state(session_id: str):

    state = store.get(session_id)

    if not state:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    return state


# --------------------------------------------------
# LIST ALL SESSIONS
# --------------------------------------------------

@app.get("/sessions")
def list_all_sessions():

    return store.list_sessions()


# --------------------------------------------------
# INSPECT SESSION
# --------------------------------------------------

@app.get("/sessions/{session_id}")
def inspect_session(session_id: str):

    return get_state(session_id)


# --------------------------------------------------
# UPDATE SESSION FIELD
# --------------------------------------------------

@app.post("/sessions/{session_id}/field")
def update_field(
    session_id: str,
    req: FieldUpdateRequest,
):

    state = get_state(session_id)

    try:

        set_field(
            state,
            req.field_name,
            req.value,
            req.confirmed,
            req.source_text,
            req.confidence,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    return store.save(state)


# --------------------------------------------------
# PROCESS CUSTOMER UTTERANCE
# --------------------------------------------------

@app.post("/sessions/{session_id}/utterance")
def process_utterance(
    session_id: str,
    req: UtteranceRequest,
):

    state = get_state(session_id)

    state.transcript.append({
        "role": "customer",
        "content": req.customer_utterance,
    })

    if req.agent_response:

        state.transcript.append({
            "role": "agent",
            "content": req.agent_response,
        })

    # Keyword fallback for loan transfer requests.
    # Production intent detection should use an LLM.

    utterance = req.customer_utterance.lower()

    transfer_terms = [
        "existing loan",
        "already have a loan",
        "reduce emi",
        "lower my emi",
        "loan transfer",
        "emi kam",
    ]

    if any(term in utterance for term in transfer_terms):

        add_transfer_intent(
            state,
            req.customer_utterance,
        )

    # Apply extracted fields from the conversation.

    for name, value in req.extracted_fields.items():

        if name in REQUIRED_FIELDS:

            set_field(
                state,
                name,
                value,
                confirmed=(req.confidence >= 0.75),
                source_text=req.customer_utterance,
                confidence=req.confidence,
            )

    return store.save(evaluate(state))


# --------------------------------------------------
# REQUEST CALLBACK
# --------------------------------------------------

@app.post("/sessions/{session_id}/callback")
def callback(
    session_id: str,
    req: CallbackRequest,
):

    state = get_state(session_id)

    return store.save(
        request_callback(
            state,
            req.preferred_time,
        )
    )


# --------------------------------------------------
# EVALUATE SESSION
# --------------------------------------------------

@app.post("/sessions/{session_id}/evaluate")
def evaluate_session(session_id: str):

    state = get_state(session_id)

    return store.save(evaluate(state))