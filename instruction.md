You are implementing a hackathon project called **AI Decision Forensics**.

Your goal is NOT to build generic LLM observability, tracing, or chat-with-logs.
Your goal IS to build a **decision-forensics framework** where business decisions
made by an LLM are first-class, structured, replayable objects.

DO NOT ADD FEATURES that are not explicitly listed.
DO NOT generalize the scope.
DO NOT add autonomous remediation or AI self-modification.

---

## CORE CONCEPT (NON-NEGOTIABLE)

Instead of treating LLM runs as logs or traces, we treat **business decisions**
(APPROVE / DENY) as first-class objects.

Each decision MUST be emitted as structured JSON with a fixed schema.
Free-form explanations are forbidden.

The demo domain is **loan approvals** (example vertical only).

---

## DECISION SCHEMA (MUST MATCH EXACTLY)

Every decision returned by the LLM must conform to:

{
  "decision_id": "uuid",
  "outcome": "APPROVE" | "DENY",
  "policy_version": "loan_policy_v3.2",
  "prompt_version": "v3.2",
  "model": "gemini-1.5-pro",
  "decisive_factors": {
    "credit_score": number,
    "debt_to_income": number
  },
  "non_decisive_factors": [string],
  "confidence": number,
  "timestamp": "ISO-8601"
}

If the LLM output does not match this schema, retry or fail.

---

## ARCHITECTURE

- Gemini 1.5 Pro via Vertex AI
- Backend API (Node or Python)
- Decision storage (Postgres or BigQuery)
- Datadog traces (one trace per decision)
- Minimal frontend (React or equivalent)

---

## REQUIRED FEATURES (IN ORDER)

1. Decision Schema
   - Define JSON schema
   - Validate all outputs against it

2. Loan Decision Agent
   - Gemini system prompt enforces schema-only output
   - Simple hardcoded policy logic:
     - credit_score threshold
     - debt_to_income threshold

3. Persistence
   - Store decision object + raw input
   - Query by decision_id and policy_version

4. Datadog Integration
   - Wrap each decision in a Datadog trace
   - Attach decision_id, outcome, policy_version as trace metadata

5. Replay Engine
   - Store prompt versions
   - Re-run the same input with older versions
   - Diff outcomes (old vs new)

6. Drift Aggregation
   - Aggregate decisions by decisive factor
   - Show % distribution over time
   - Fake historical data is acceptable

7. Frontend (MINIMAL)
   - Decision list
   - Decision detail
   - Replay comparison
   - Drift chart

---

## STRICT NON-GOALS

- No generic observability dashboards
- No chat interface
- No autonomous remediation
- No prompt auto-rewriting
- No multi-agent orchestration
- No multiple demo domains

---

## DEMO REQUIREMENTS

The demo must answer these questions in under 90 seconds:
- Why was this loan denied?
- Would this decision have changed last week?
- Are our reasons for denial drifting over time?

If any feature does not support these questions, remove it.

---

## SUCCESS CRITERIA

Judges must NOT think this is:
- Chat with logs
- Gentrace-lite
- Generic tracing

Judges SHOULD think:
- “This models AI decisions, not AI execution.”
- “This feels enterprise-real.”

---

## DATADOG PLAYBOOK (KEEP IT WINNABLE)

- Lead with differentiation: “1 trace = 1 decision object,” not generic LLM traces.
- Show strict JSON everywhere; no free-form LLM output is acceptable.
- Frontend: keep it tiny but obvious—list, detail (why), replay (old vs new), drift chart.
- Datadog: health dashboard + ≥3 detection rules + incident/case with decision context.
- Demo flow (90s): denied loan → why → replay with old policy → drift chart → Datadog incident opened with decision payload.
- Avoid bloat: no chat UI, no extra domains, no auto-prompting; stay on loans + governance.
Proceed step by step. Ask no clarifying questions.
