import json
import os
from pathlib import Path

import requests
import streamlit as st

st.set_page_config(
    page_title="Aangan Capital LAP Voice AI",
    page_icon="☎️",
    layout="wide",
)

st.title("Aangan Capital LAP Voice AI")
st.caption("Voice AI Lead Qualification & Callback Review Dashboard")

api = st.sidebar.text_input(
    "API URL",
    "http://127.0.0.1:8000",
).rstrip("/")

refresh_seconds = st.sidebar.slider(
    "Auto-refresh interval (seconds)",
    min_value=5,
    max_value=60,
    value=10,
)

if st.sidebar.button("Refresh Leads"):
    st.rerun()

st.sidebar.caption("Refresh interval applies while the dashboard is open.")

try:
    response = requests.get(
        f"{api}/api/bolna/leads",
        timeout=10,
    )

    response.raise_for_status()

    leads = response.json()

except Exception as e:
    st.error(f"Unable to connect to API: {e}")
    leads = []

total = len(leads)

interested = sum(
    1 for lead in leads
    if lead.get("interest_status") == "interested"
)

callbacks = sum(
    1 for lead in leads
    if lead.get("interest_status") == "callback_requested"
)

ready = sum(
    1 for lead in leads
    if lead.get("review_status") == "ready_for_review"
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Leads", total)
col2.metric("Interested", interested)
col3.metric("Callbacks", callbacks)
col4.metric("Ready for Review", ready)

st.divider()

st.subheader("Lead Qualification Records")

if not leads:

    st.info(
        "No leads received yet. "
        "Complete a Bolna test call to populate this dashboard."
    )

else:

    interest_options = [
        "All",
        "interested",
        "not_interested",
        "callback_requested",
        "human_requested",
        "undecided",
    ]

    selected_status = st.selectbox(
        "Filter by Interest Status",
        interest_options,
    )

    filtered = leads

    if selected_status != "All":

        filtered = [
            lead for lead in leads
            if lead.get("interest_status") == selected_status
        ]

    table = []

    for lead in filtered:

        table.append({
            "Lead ID": lead.get("lead_id"),
            "Customer": lead.get("customer_name"),
            "Identity": lead.get("identity_confirmed"),
            "Property": lead.get("property_available"),
            "Loan Amount": lead.get("loan_amount"),
            "Purpose": lead.get("loan_purpose"),
            "Employment": lead.get("employment_profile"),
            "Interest": lead.get("interest_status"),
            "Consent": lead.get("consent_to_followup"),
            "Callback": lead.get("callback_preference"),
            "Review": lead.get("review_status"),
            "Call Status": lead.get("call_status"),
        })

    st.dataframe(
        table,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Lead Details")

    lead_ids = [
        lead["lead_id"]
        for lead in filtered
        if lead.get("lead_id")
    ]

    if lead_ids:

        selected_id = st.selectbox(
            "Select Lead ID",
            lead_ids,
        )

        selected = next(
            lead for lead in filtered
            if lead["lead_id"] == selected_id
        )

        st.json(selected)

        st.subheader("Conversation Summary")

        st.write(
            selected.get(
                "conversation_summary",
                "No summary available",
            )
        )

        st.subheader("Call Transcript")

        transcript = selected.get("transcript")

        if transcript:

            st.text_area(
                "Transcript",
                value=transcript,
                height=350,
            )

        else:

            st.info("No transcript was received for this lead.")

        recording = selected.get("recording_url")

        if recording:

            st.markdown(
                f"[Listen to call recording]({recording})"
            )

        st.subheader("Callback Details")

        st.write(
            selected.get(
                "callback_preference",
                "No callback requested",
            )
        )

        st.write(
            "Follow-up Consent: "
            + str(selected.get("consent_to_followup"))
        )

st.divider()

st.subheader("Local Lead Database")

log_path = Path(
    os.getenv("DATA_DIR", "data")
) / "leads.jsonl"

if log_path.exists():

    rows = []

    for line in log_path.read_text(
        encoding="utf-8",
    ).splitlines():

        try:
            rows.append(json.loads(line))

        except json.JSONDecodeError:
            continue

    st.write(f"Stored records: {len(rows)}")

else:

    st.info("No local lead records available.")

st.divider()

st.subheader("Voice AI Sessions")

session_response = None

try:

    session_response = requests.get(
        f"{api}/sessions",
        timeout=5,
    )

    session_response.raise_for_status()

    sessions = session_response.json()

    if sessions:

        st.dataframe(
            sessions,
            width="stretch",
            hide_index=True,
        )

    else:

        st.info("No voice AI sessions created yet.")

except Exception:

    st.info("Voice AI session API is currently unavailable.")
