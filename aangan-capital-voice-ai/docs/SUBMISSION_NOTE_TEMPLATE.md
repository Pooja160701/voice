# Submission note (edit to reflect your actual work)

I designed the Aangan Capital LAP voice agent using Bolna as the hosted voice runtime and a deterministic Python qualification layer to keep business-rule decisions separate from conversational LLM behavior.

I planned for sequential and out-of-order answers, multiple answers in one turn, wrong-person and busy-call handling, callback requests, customer refusal, existing-loan/EMI-transfer intent, the ₹75 lakh cap, agricultural property, original-document availability, bank-vs-cash income, tenure boundaries, contradictions, ambiguous numeric transcripts, Hindi/Hinglish, interruptions, and questions about rates or approval.

After testing, I reviewed the call recordings and transcripts, identified the specific failures below, and revised the prompt/rules:
- [Actual issue 1 and evidence]
- [Actual change 1]
- [Actual issue 2 and evidence]
- [Actual change 2]

Recordings and call logs:
- English call: [real share link]
- Hindi call: [real share link]
- Edge-case call: [real share link]

This is a preliminary qualification assistant only. It does not make final lending decisions or promise approval.
