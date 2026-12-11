# Voice Agent Test Report

> Fill this only after running actual calls. Do not fabricate recordings, transcripts, pass rates, or results.

## Build
- Date/time:
- Bolna agent ID/name:
- Voice / STT / LLM / TTS configuration:
- Prompt revision:
- API/rules engine connected? (yes/no; explain):
- Tester:

## Scenario results
| Test ID | Scenario | Expected outcome | Actual outcome | Recording/log link | Pass/Fail | Issue found | Prompt/code change |
|---|---|---|---|---|---|---|
| EN-01 | English happy path | Qualified | | | | |
| HI-01 | Hindi happy path | Qualified | | | | |
| DQ-01 | Agricultural property | Disqualified | | | | |
| DQ-02 | Cash-only income | Disqualified | | | | |
| TR-01 | Existing loan / EMI reduction | Transfer specialist | | | | |
| ASR-01 | Ambiguous amount | Clarification | | | | |

## Critical checks
- [ ] No offer disclosed before identity verification
- [ ] No fabricated rate, fee, approval, EMI or valuation rule
- [ ] No false qualification
- [ ] Handoff only after all required fields captured
- [ ] Transfer logic overrides fresh-loan qualification
- [ ] Hindi test completed and reviewed
- [ ] Audio and transcript reviewed together
- [ ] All shared links tested in an incognito/private window

## What broke
Describe specific actual behavior and quote only short relevant transcript excerpts.

## What changed
Explain the prompt or code change and why it should prevent the issue.

## Remaining limitations
List anything not implemented, not tested, or platform-dependent.
