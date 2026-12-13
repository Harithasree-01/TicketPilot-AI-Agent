# TicketPilot: Support Ticket Triage Agent (Week 3)

An autonomous customer support triage agent built with Python and the Google GenAI SDK (`gemini-3.5-flash-lite` + `gemini-embedding-001`), combining tool-calling with Retrieval-Augmented Generation (RAG) for policy-grounded replies.

## What Changed in Week 3

- **Policy Knowledge Base (`policies/`):** Added 4 structured company policy documents (`refund_policy.txt`, `shipping_policy.txt`, `escalation_policy.txt`, and `warranty_policy.txt`) covering return windows, delivery timelines, escalation rules, and hardware warranties.
- **Chunking & Disk Embedding Cache (`policy_embeddings_cache.json`):** Implemented `chunk_text()` and SHA-256 content hashing so policy chunks are embedded once via `gemini-embedding-001` and loaded from local JSON cache on subsequent runs with zero redundant embedding API calls.
- **Callable Retrieval Tool (`search_policy_docs`):** Exposed semantic cosine-similarity search as a callable tool alongside `classify_ticket_category`, `lookup_order_status`, and `check_refund_eligibility`.
- **Grounded Citations & Hallucination Guardrails:** Updated the system prompt and output format so every policy-related reply cites exact source chunk IDs (e.g., `refund_policy.txt#chunk_1`) and honestly states when a policy cannot be confirmed rather than inventing rules.

## How to Run

1. Install dependencies and add `GEMINI_API_KEY` to `.env`:
   ```bash
   pip install google-genai python-dotenv