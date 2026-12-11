# Bolna setup & integration checklist

## Configure hosted agent
1. Sign in to Bolna and create a new agent for the Aangan Capital LAP test.
2. Use a professional, calm voice; avoid an overly cheerful sales voice.
3. Configure an English voice agent for the English test and a Hindi-capable agent/setting for the Hindi test. Confirm whether the chosen STT/TTS supports Hindi and code-switching in your account.
4. Paste the system prompt from `prompts/aangan_lap_system_prompt.md`.
5. Add runtime context values: company/customer/agent name, agent gender, date/day/time, language and approved product context.
6. Add a safe product context. Current assignment-approved facts: existing customer offer, Loan Against Property, maximum ₹75 lakh, and checklist/criteria. No interest rate or fee was supplied.
7. Use a test customer/your own phone first. Obtain consent and avoid mass outbound calling.
8. Run test calls, download/export audio and transcript/call logs if your account exposes these.
9. Review calls manually and record actual issues/changes in the test report.

## Connecting this repository
This API is an independent rules endpoint. If Bolna agent configuration supports custom tools, webhook calls, or post-call data delivery for your account:
- Deploy API to a secure HTTPS host.
- Configure the agent to submit only structured extracted fields to `/sessions/{id}/field` or `/utterance`.
- Configure authentication/signature validation before exposing it publicly (not implemented in this demo).
- Confirm payload format in current Bolna docs/dashboard; do not assume a specific webhook schema.
- Test one field update, one disqualification, and one completed lead before live usage.

## Practical first version
For the hiring assignment, a robust prompt + hosted Bolna calls + this local Python evaluator is enough to demonstrate approach, provided you are transparent about what was integrated and what was simulated. Do not claim the API is connected to live calls until the integration has actually been completed.
