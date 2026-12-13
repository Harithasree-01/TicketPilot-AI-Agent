# TicketPilot: Support Ticket Triage Agent (Week 2)

An autonomous customer support triage agent built with Python and the Google GenAI SDK (`gemini-3.5-flash-lite`).

## What Changed in Week 2
- **Multi-Tool Workflow:** Upgraded from a single lookup function to a 3-tool architecture:
  1. `classify_ticket_category(text)` — Categorizes tickets into `billing`, `shipping`, `bug`, or `other`.
  2. `lookup_order_status(order_id)` — Fetches order status and delivery timeline from the mock order database.
  3. `check_refund_eligibility(order_id)` — Verifies whether an order was delivered within the 30-day return window.
- **Multi-Round Tool-Calling Loop:** Implemented a `while` loop that maintains conversation history across rounds so the agent can call multiple tools sequentially before drafting a reply.
- **Safety Cap:** Added `MAX_ROUNDS = 5` with warning logs to prevent runaway tool-calling loops.
- **Prompt & Classifier Tuning:** Added `"return"` to the billing keyword rules and explicit system prompt instructions so return/refund tickets consistently trigger both classification and eligibility checks.

## How to Run
```bash
python ticketpilot_agent.py