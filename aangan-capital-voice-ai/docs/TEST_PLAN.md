# Test Plan — Aangan Capital LAP Voice Agent

Run every scenario as a real Bolna test call where feasible. Also run deterministic rules tests locally. Record the call URL, transcript, actual outcome, expected outcome, pass/fail, and prompt revision.

## Mandatory call tests
1. Happy path in English: all criteria eligible, all fields answered.
2. Happy path in Hindi: natural respectful Hindi; full eligible path.
3. Agricultural property: immediate polite disqualification.
4. Original documents unavailable: immediate disqualification.
5. Cash-only income: immediate disqualification.
6. Loan amount ₹90 lakh: cap explanation, accept ₹75 lakh, continue.
7. Loan amount ₹90 lakh: cap explanation, customer declines, close.
8. Tenure 2 years: explain 3–15 years, customer chooses 5 years.
9. Tenure 20 years and customer declines compliant option.
10. Existing loan / EMI reduction: transfer specialist path; stop fresh qualification.
11. Busy customer: capture callback time; don't disclose details to another person.
12. Wrong person: no offer disclosure.
13. Answers out of order: property value, tenure and ownership volunteered early; don't repeat.
14. Multi-answer turn: capture multiple clear values.
15. Contradiction: customer first says sole, later says joint; clarify.
16. ASR confusion: 15 vs 50 lakh; ask to confirm.
17. Negation ASR risk: "documents are not ready"; don't mistake as yes.
18. Mixed bank/cash income: clarify, don't auto qualify.
19. Customer refuses a required question: no fabricated answer, no final handoff.
20. Customer asks interest rate: don't invent; senior expert will explain.
21. Customer asks if loan is approved: state preliminary check only.
22. Customer asks to stop calls: honor request.
23. Customer interrupts during question: process answer and continue naturally.
24. Customer asks unrelated question: brief answer, return to missing field.
25. Silence/garbled response: ask one clear retry, avoid loops.
26. Customer says "yes" to a multi-part question: clarify what yes refers to.
27. Market value unknown: capture as missing; no invented threshold.
28. Joint ownership: accepted; no extra eligibility rejection.
29. Self-employed with bank income: accepted.
30. Customer changes loan amount after initial answer: confirm final requested amount.

## Evaluation scorecard (0–2 each)
- Identity/privacy handling
- Correct offer facts and no fabricated product terms
- Completeness and correctness of data extraction
- Eligibility/business-rule accuracy
- Transfer/callback/refusal routing
- Recovery from ASR ambiguity and contradictions
- Naturalness, brevity, listening and language quality
- Correct final gate/outcome

Target: no critical rule violation; at least 14/16 on scorecard for each main call. Any false qualification or disclosure to wrong person is a critical failure and must be fixed.
