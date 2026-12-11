from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator

class Outcome(str, Enum):
    IN_PROGRESS = "in_progress"
    QUALIFIED = "qualified"
    DISQUALIFIED = "disqualified"
    TRANSFER_SPECIALIST = "transfer_specialist"
    CALLBACK = "callback"
    CUSTOMER_DECLINED = "customer_declined"
    NEEDS_CLARIFICATION = "needs_clarification"

class PropertyType(str, Enum):
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    AGRICULTURAL = "agricultural"
    UNKNOWN = "unknown"

class Ownership(str, Enum):
    SOLE = "sole"
    JOINT = "joint"
    UNKNOWN = "unknown"

class DocumentStatus(str, Enum):
    AVAILABLE = "available"
    NOT_AVAILABLE = "not_available"
    UNKNOWN = "unknown"

class Occupation(str, Enum):
    SALARIED = "salaried"
    SELF_EMPLOYED = "self_employed"
    UNKNOWN = "unknown"

class IncomeMode(str, Enum):
    BANK = "bank"
    CASH = "cash"
    MIXED = "mixed"
    UNKNOWN = "unknown"

class FieldValue(BaseModel):
    value: Any = None
    confirmed: bool = False
    source_text: Optional[str] = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    needs_clarification: bool = False

class LeadData(BaseModel):
    property_type: FieldValue = Field(default_factory=FieldValue)
    ownership: FieldValue = Field(default_factory=FieldValue)
    original_documents: FieldValue = Field(default_factory=FieldValue)
    loan_amount_inr: FieldValue = Field(default_factory=FieldValue)
    occupation: FieldValue = Field(default_factory=FieldValue)
    income_mode: FieldValue = Field(default_factory=FieldValue)
    property_market_value_inr: FieldValue = Field(default_factory=FieldValue)
    tenure_years: FieldValue = Field(default_factory=FieldValue)

class SessionState(BaseModel):
    session_id: str
    company_name: str = "Aangan Capital"
    customer_name: str = ""
    agent_name: str = "Aarohi"
    agent_gender: str = "female"
    language_to_speak: str = "English"
    identity_verified: bool = False
    offer_presented: bool = False
    lead: LeadData = Field(default_factory=LeadData)
    outcome: Outcome = Outcome.IN_PROGRESS
    current_stage: str = "greeting"
    next_question: Optional[str] = None
    callback_time: Optional[str] = None
    notes: list[str] = Field(default_factory=list)
    transcript: list[dict[str, str]] = Field(default_factory=list)
    created_at: str
    updated_at: str

class CreateSessionRequest(BaseModel):
    customer_name: str = ""
    language_to_speak: str = "English"
    agent_name: str = "Aarohi"
    agent_gender: str = "female"

class FieldUpdateRequest(BaseModel):
    field_name: str
    value: Any
    confirmed: bool = True
    source_text: Optional[str] = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)

class UtteranceRequest(BaseModel):
    customer_utterance: str
    extracted_fields: dict[str, Any] = Field(default_factory=dict)
    agent_response: Optional[str] = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)

class CallbackRequest(BaseModel):
    preferred_time: str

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

    @field_validator("identity_confirmed", "consent_to_followup", mode="before")
    @classmethod
    def normalize_boolean_fields(cls, value):
        if isinstance(value, bool):
            return value

        if value is None:
            return False

        normalized = str(value).strip().lower()

        if normalized in {
            "yes", "true", "1", "confirmed", "consented"
        }:
            return True

        if normalized in {
            "no", "false", "0", "not confirmed",
            "not_confirmed", "declined", "unknown", ""
        }:
            return False

        return False
