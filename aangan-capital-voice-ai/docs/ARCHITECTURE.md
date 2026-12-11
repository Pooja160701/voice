# Architecture

```mermaid
flowchart TD
  Customer --> Bolna[Bolna Voice Agent / Call Runtime]
  Bolna --> STT[Speech-to-Text]
  STT --> Prompt[System Prompt + Conversation Context]
  Prompt --> LLM[LLM: intent + answer extraction + natural response]
  LLM --> State[Structured session state]
  State --> API[FastAPI qualification API]
  API --> Rules[Deterministic Python eligibility rules]
  Rules --> Outcome{Outcome}
  Outcome --> Qualified[Preliminarily qualified]
  Outcome --> DQ[Disqualified / not proceeding]
  Outcome --> Transfer[Transfer specialist]
  Outcome --> Callback[Callback requested]
  Outcome --> Clarify[Clarification / missing field]
  Outcome --> Store[JSONL prototype logs]
  Store --> Dashboard[Streamlit review dashboard]
  Bolna --> TTS[Text-to-Speech]
  TTS --> Customer
```

## Design principles
- LLM for conversation, semantic interpretation, extraction, and language.
- Python rules for authoritative eligibility and workflow decisions.
- Explicit confidence and clarification flags; uncertain transcript never satisfies a gate.
- Transfer intent interrupts fresh-loan flow.
- No customer data is required in the code repository.
- Local JSONL storage is a demo only; production requires a secured database, retention and access policy.

## Assignment interpretation
PDF describes seven checklist items, while item 5 contains two separate capture values (occupation and income mode). Implementation tracks eight slots to avoid losing either. Market value is collected but no eligibility threshold is provided in the PDF, so none is invented.
