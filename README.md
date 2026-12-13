# TicketPilot: Support Ticket Triage Agent (Week 4)

A production-ready customer support triage agent built with Python, FastAPI, and the Google GenAI SDK (`gemini-3.5-flash-lite` + `gemini-embedding-001`). TicketPilot combines multi-tool execution, Retrieval-Augmented Generation (RAG) over local policy documents, automated evaluation, escalation guardrails, and structured audit logging.

## Architecture & Features

- **FastAPI Service (`api.py`):** Exposes `POST /triage` (and `POST /triage/batch` for load checks) with Pydantic input validation (rejecting blank subjects/bodies with `422`) and safe error handling so upstream API failures return structured `502` responses rather than unhandled crashes.
- **Policy-Grounded RAG (`policies/` + `policy_embeddings_cache.json`):** Splits company policy documents (`refund_policy.txt`, `shipping_policy.txt`, `escalation_policy.txt`, `warranty_policy.txt`) into chunks, caches SHA-256 content-addressed embeddings on disk via `gemini-embedding-001`, and retrieves relevant policy rules via cosine similarity (`search_policy_docs`).
- **Safety Guardrails (`escalate_to_human`):** Forces escalation to a human support specialist whenever classification confidence falls below `0.70` or a policy-related ticket lacks retrieved policy coverage, preventing hallucinated policy rules.
- **Automated Evaluation Suite (`evaluate.py` + `eval_tickets.json`):** Runs 10 ground-truth test tickets covering shipping, refunds, warranties, bugs, billing escalations, and ungrounded edge cases—improving from 70.0% to **100.0% accuracy** after prompt and tool-selection tuning.
- **Audit Logging (`triage_audit.log`):** Records UTC timestamp, ticket ID, predicted category, tools invoked, and escalation status for every processed request.

## Setup & Installation

1. Install dependencies:
   ```bash
   pip install google-genai python-dotenv fastapi uvicorn pydantic