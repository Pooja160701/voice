import json
import os
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from . import store

router = APIRouter(prefix="/api/bolna", tags=["Bolna Integration"])


class BolnaLeadRequest(BaseModel):
    customer_name: Optional[str] = None
    identity_confirmed: bool = False
    property_available: Optional[str] = None
    loan_purpose: Optional[str] = None
    loan_amount: Optional[str] = None
    employment_profile: Optional[str] = None
    interest_status: str = "undecided"
    callback_preference: Optional[str] = None
    consent_to_followup: bool = False
    conversation_summary: Optional[str] = None
    bolna_execution_id: Optional[str] = None
    transcript: Optional[str] = None
    recording_url: Optional[str] = None


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value

    if value is None:
        return False

    return str(value).strip().lower() in {
        "yes", "true", "1", "confirmed", "consented"
    }


def get_extractions(payload: dict) -> dict:
    """
    Supports Bolna extractions in:
    extracted_data
    extracted_data -> LAP Lead Qualification
    extracted_data -> LAP Lead Qualification -> field
    """

    data = payload.get("extracted_data") or {}

    if isinstance(data, str):
        try:
            data = json.loads(data)
        except json.JSONDecodeError:
            return {}

    if not isinstance(data, dict):
        return {}

    category = data.get("LAP Lead Qualification")

    if isinstance(category, dict):
        return category

    return data


def find_value(data: dict, *names, default=None):
    """
    Case-insensitive extraction lookup.
    Supports common variations in extraction field names.
    """

    normalized = {
        str(key).strip().lower().replace(" ", "_"): value
        for key, value in data.items()
    }

    for name in names:
        key = name.strip().lower().replace(" ", "_")

        if key in normalized:
            value = normalized[key]

            if isinstance(value, dict):
                value = value.get("objective") or value.get("subjective")

            if value is not None:
                return value

    return default


def normalize_interest(value):
    value = str(value or "undecided").strip().lower()

    mapping = {
        "interested": "interested",
        "not interested": "not_interested",
        "not_interested": "not_interested",
        "callback requested": "callback_requested",
        "callback_requested": "callback_requested",
        "human requested": "human_requested",
        "human_requested": "human_requested",
        "undecided": "undecided",
    }

    return mapping.get(value, "undecided")


def build_lead(payload: dict) -> dict:
    extracted = get_extractions(payload)

    context = payload.get("context_details") or {}
    if not isinstance(context, dict):
        context = {}

    execution_id = (
        payload.get("id")
        or payload.get("execution_id")
        or payload.get("run_id")
    )

    customer_name = (
        find_value(extracted, "Customer Name", "customer_name")
        or context.get("customer_name")
        or context.get("name")
    )

    identity = find_value(
        extracted,
        "Identity Confirmed",
        "identity_confirmed",
        default=False,
    )

    property_available = find_value(
        extracted,
        "Property Available",
        "property_available",
    )

    loan_amount = find_value(
        extracted,
        "Loan Amount",
        "loan_amount",
    )

    loan_purpose = find_value(
        extracted,
        "Loan Purpose",
        "loan_purpose",
    )

    employment = find_value(
        extracted,
        "Employment Profile",
        "employment_profile",
    )

    interest = find_value(
        extracted,
        "Interest Status",
        "interest_status",
        default="undecided",
    )

    consent = find_value(
        extracted,
        "Follow-up Consent",
        "Follow Up Consent",
        "consent_to_followup",
        default=False,
    )

    callback = find_value(
        extracted,
        "Callback Preference",
        "callback_preference",
    )

    summary = (
        payload.get("summary")
        or find_value(
            extracted,
            "Conversation Summary",
            "conversation_summary",
        )
    )

    transcript = payload.get("transcript")

    recording = (
        (payload.get("telephony_data") or {}).get("recording_url")
        or payload.get("recording_url")
    )

    return {
        "customer_name": customer_name or "Not provided",
        "identity_confirmed": to_bool(identity),
        "property_available": property_available,
        "loan_purpose": loan_purpose,
        "loan_amount": str(loan_amount) if loan_amount is not None else None,
        "employment_profile": employment,
        "interest_status": normalize_interest(interest),
        "callback_preference": callback,
        "consent_to_followup": to_bool(consent),
        "conversation_summary": summary,
        "bolna_execution_id": execution_id,
        "transcript": transcript,
        "recording_url": recording,
        "agent_id": payload.get("agent_id"),
        "call_status": payload.get("status"),
        "call_duration": payload.get("conversation_duration"),
        "source": "bolna_voice_ai",
    }


def save_lead(lead: dict):
    lead["lead_id"] = str(uuid4())
    lead["received_at"] = utc_now()

    if not lead.get("identity_confirmed"):
        lead["review_status"] = "identity_unconfirmed"

    elif not lead.get("consent_to_followup"):
        lead["review_status"] = "consent_missing"

    elif lead.get("interest_status") == "not_interested":
        lead["review_status"] = "customer_declined"

    else:
        lead["review_status"] = "ready_for_review"

    return store.save_lead(lead)


@router.post("/leads")
def receive_manual_lead(req: BolnaLeadRequest):
    """
    Existing curl/test endpoint.
    """

    lead = req.model_dump()
    saved = save_lead(lead)

    return {
        "status": "success",
        "message": "LAP lead saved successfully",
        "lead_id": saved["lead_id"],
        "interest_status": saved["interest_status"],
        "review_status": saved["review_status"],
    }


@router.get("/leads")
def get_leads():
    return store.list_leads()


@router.get("/leads/{lead_id}")
def get_lead(lead_id: str):
    for lead in store.list_leads():
        if lead.get("lead_id") == lead_id:
            return lead

    raise HTTPException(status_code=404, detail="Lead not found")


@router.post("/webhook")
async def bolna_completed_call_webhook(request: Request):
    """
    Bolna completed-call webhook.
    Receives transcript, extracted fields and execution metadata.
    """

    try:
        payload = await request.json()

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook JSON",
        )

    if not isinstance(payload, dict):
        raise HTTPException(
            status_code=400,
            detail="Webhook body must be a JSON object",
        )

    status = str(payload.get("status") or "").lower()

    # Ignore in-progress and other non-final updates.
    if status and status not in {
        "completed",
        "call-disconnected",
    }:
        return {
            "status": "ignored",
            "reason": "Call is not completed",
            "call_status": status,
        }

    lead = build_lead(payload)

    execution_id = lead.get("bolna_execution_id")

    # Don't create empty records for unanswered or failed calls.
    if not lead.get("transcript") and not lead.get("conversation_summary"):
        return {
            "status": "ignored",
            "reason": "No conversation transcript or summary",
        }

    if not execution_id:
        execution_id = str(uuid4())
        lead["bolna_execution_id"] = execution_id

    saved = save_lead(lead)

    return {
        "status": "success",
        "message": "Bolna call processed",
        "lead_id": saved["lead_id"],
        "execution_id": execution_id,
        "review_status": saved["review_status"],
    }
