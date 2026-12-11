import json
import os
from pathlib import Path
from threading import Lock

from .models import SessionState
from .rules import utc_now

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

SESSIONS: dict[str, SessionState] = {}

LEADS_FILE = DATA_DIR / "leads.jsonl"

LEADS_LOCK = Lock()


def save(state: SessionState) -> SessionState:
    state.updated_at = utc_now()

    SESSIONS[state.session_id] = state

    with (DATA_DIR / "sessions.jsonl").open(
        "a",
        encoding="utf-8",
    ) as f:
        f.write(state.model_dump_json() + "\n")

    return state


def get(session_id: str) -> SessionState | None:
    return SESSIONS.get(session_id)


def list_sessions() -> list[SessionState]:
    return list(SESSIONS.values())


def save_lead(lead: dict) -> dict:
    """
    Persist a lead in JSONL.
    Prevent duplicate completed-call webhook deliveries
    using Bolna execution ID.
    """

    with LEADS_LOCK:

        execution_id = lead.get("bolna_execution_id")

        if execution_id:

            existing_leads = list_leads_unlocked()

            for existing in existing_leads:

                if existing.get("bolna_execution_id") == execution_id:
                    return existing

        with LEADS_FILE.open(
            "a",
            encoding="utf-8",
        ) as f:

            f.write(
                json.dumps(
                    lead,
                    ensure_ascii=False,
                ) + "\n"
            )

    return lead


def list_leads_unlocked() -> list[dict]:
    """
    Internal reader.
    Called while LEADS_LOCK is already held.
    """

    if not LEADS_FILE.exists():
        return []

    leads = []

    for line in LEADS_FILE.read_text(
        encoding="utf-8",
    ).splitlines():

        try:
            leads.append(json.loads(line))

        except json.JSONDecodeError:
            continue

    return leads


def list_leads() -> list[dict]:
    """
    Read all saved lead records.
    """

    with LEADS_LOCK:
        return list_leads_unlocked()