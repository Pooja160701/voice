# Aangan Capital LAP Voice AI — Bolna + Eligibility Engine

Assignment prototype for an AI voice agent that contacts existing Aangan Capital customers, explains a Loan Against Property (LAP) offer up to ₹75 lakh, performs preliminary qualification, and routes eligible leads to a senior loan expert.

## What is included
- Bolna-ready full system prompt (English/Hindi language behavior and all assignment variables)
- Deterministic Python eligibility/state engine, independent of LLM judgement
- FastAPI service exposing qualification and session endpoints
- Streamlit call/session review dashboard using local JSONL records
- 25+ automated unit tests covering assignment rules and edge cases
- Customer simulation scripts in English, Hindi, and Hinglish
- Bolna setup checklist, architecture, evaluation rubric, test report template, and submission note template

## Important honest limitation
This repository is the complete application-side prototype. It does **not** provision a Bolna account, buy a phone number, launch outbound calls, configure a provider, or create shareable call recordings. Those actions require your Bolna account and explicit configuration. Use Bolna Agent Studio and connect this service only through a supported webhook/custom tool integration after confirming the current Bolna interface. Do not claim test calls were run until you have actually run and reviewed them.

## Assignment rules implemented
- Verify identity before disclosing offer.
- Fresh LAP offer up to ₹75,00,000.
- Eligible property: residential, commercial, industrial; agricultural disqualifies.
- Sole/joint ownership both allowed.
- Original documents must be available.
- Loan amount <= ₹75 lakh; above cap requires asking whether customer will proceed at ₹75 lakh.
- Salaried/self-employed both allowed; income must be via bank, cash income disqualifies.
- Market value is captured; assignment provides no minimum/maximum market-value rule.
- Tenure 3–15 years.
- Existing property loan / EMI-reduction intent triggers transfer-specialist path.
- Handoff only after all required fields have been answered and validated.
- Capture answers out of order and never re-ask clearly answered fields.
- Unclear/contradictory data requires clarification, never guessing.

## Quick start (Windows PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

Dashboard (new terminal):
```powershell
streamlit run dashboard.py
```

Tests:
```powershell
pytest -q
```

## API overview
- `POST /sessions` — create a call/session state
- `GET /sessions/{session_id}` — inspect current state
- `POST /sessions/{session_id}/utterance` — submit an extracted customer utterance and structured field updates
- `POST /sessions/{session_id}/field` — update one known field
- `POST /sessions/{session_id}/evaluate` — get outcome / next missing field
- `GET /health` — health check

The prototype expects the voice platform/LLM to extract structured answers, then sends them to the deterministic engine. For production, authenticate webhooks, add persistent DB storage, encrypt PII, establish retention policies, and ensure consent/DND compliance.

## Suggested Bolna configuration
1. Create a new agent in Bolna Agent Studio.
2. Choose a professional, calm voice; configure supported Hindi/English speech recognition and TTS.
3. Paste `prompts/aangan_lap_system_prompt.md` into agent instructions.
4. Configure the assignment runtime variables (or inject them in the platform's supported context format).
5. Start with manual/inbound test calls or a permitted test recipient; don't mass-call real customers.
6. If Bolna supports your account's custom function/webhook path, connect it to the FastAPI service. Otherwise use the prompt's state-tracking instructions and export structured call data to the API after each call.
7. Review transcript + audio, complete the test matrix, and update `docs/TEST_REPORT_TEMPLATE.md`.
8. Share only real recording/log links with the required visibility; never fabricate them.

## Demo simulation
`python scripts/simulate_qualification.py` runs a sample valid qualification through the rule engine.

## Repository structure
```text
app/
  __init__.py
  models.py
  rules.py
  store.py
  main.py
prompts/
  aangan_lap_system_prompt.md
docs/
  ARCHITECTURE.md
  BOLNA_SETUP.md
  TEST_PLAN.md
  TEST_REPORT_TEMPLATE.md
  SUBMISSION_NOTE_TEMPLATE.md
  DATA_PRIVACY_AND_BOUNDARIES.md
tests/
  test_rules.py
scripts/
  simulate_qualification.py
dashboard.py
requirements.txt
.env.example
```
