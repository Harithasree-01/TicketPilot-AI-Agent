import os
import json
import time
import math
import hashlib
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Load environment variables (.env) and initialize Gemini client
load_dotenv()
client = genai.Client()

CHAT_MODEL = "gemini-3.5-flash-lite"
EMBED_MODEL = "gemini-embedding-001"
POLICIES_DIR = Path("policies")
CACHE_FILE = Path("policy_embeddings_cache.json")
MAX_ROUNDS = 5

# Mock Order Database
ORDERS_DB = {
    "A123": {"customer": "Arun", "product": "Wireless Headphones", "status": "Shipped", "days_since_delivery": 0},
    "B456": {"customer": "Priya", "product": "Mechanical Keyboard", "status": "Delivered", "days_since_delivery": 4},
    "C789": {"customer": "Meera", "product": "Smartwatch", "status": "Delivered", "days_since_delivery": 45},
    "D101": {"customer": "Rahul", "product": "USB-C Hub", "status": "Delivered", "days_since_delivery": 12},
}


# ============================================================
# RAG KNOWLEDGE BASE: CHUNKING, CACHING & COSINE SIMILARITY
# ============================================================

def chunk_text(text: str, max_words: int = 120) -> list[str]:
    """Splits policy documents into focused paragraph/rule chunks."""
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    chunks = []
    current_chunk = []
    current_words = 0

    for line in lines:
        word_count = len(line.split())
        if current_chunk and (current_words + word_count > max_words):
            chunks.append("\n".join(current_chunk))
            current_chunk = [line]
            current_words = word_count
        else:
            current_chunk.append(line)
            current_words += word_count

    if current_chunk:
        chunks.append("\n".join(current_chunk))
    return chunks


def get_embedding(text: str) -> list[float]:
    """Generates an embedding vector with simple retry handling."""
    for attempt in range(3):
        try:
            res = client.models.embed_content(
                model=EMBED_MODEL,
                contents=text,
            )
            return res.embeddings[0].values
        except Exception as e:
            if attempt < 2:
                time.sleep(5)
            else:
                raise e


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """Computes cosine similarity between two embedding vectors."""
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot_product / (norm_a * norm_b)


def build_or_load_policy_index() -> list[dict]:
    """Loads cached embeddings from JSON, only embedding new/changed chunks."""
    cache = {}
    if CACHE_FILE.exists():
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            cache = json.load(f)

    index = []
    new_embeddings_count = 0

    if not POLICIES_DIR.exists():
        print("Warning: 'policies/' directory not found!")
        return index

    for file_path in sorted(POLICIES_DIR.glob("*.txt")):
        content = file_path.read_text(encoding="utf-8")
        chunks = chunk_text(content, max_words=120)

        for idx, chunk in enumerate(chunks, start=1):
            chunk_hash = hashlib.sha256(chunk.encode("utf-8")).hexdigest()
            chunk_id = f"{file_path.name}#chunk_{idx}"

            if chunk_hash in cache:
                vector = cache[chunk_hash]
            else:
                vector = get_embedding(chunk)
                cache[chunk_hash] = vector
                new_embeddings_count += 1
                time.sleep(0.5)

            index.append({
                "chunk_id": chunk_id,
                "source_file": file_path.name,
                "text": chunk,
                "embedding": vector,
            })

    if new_embeddings_count > 0:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2)
        print(f"[RAG Index] Embedded {new_embeddings_count} new chunk(s) and saved to {CACHE_FILE}.")
    else:
        print(f"[RAG Cache] Loaded {len(index)} policy chunks from {CACHE_FILE} (0 API embedding calls).")

    return index


# Initialize the vector index once at startup
POLICY_INDEX = build_or_load_policy_index()
CURRENT_TICKET_TOOLS = []


# ============================================================
# AGENT TOOLS (WEEK 2 TOOLS + WEEK 3 RAG RETRIEVAL TOOL)
# ============================================================

def classify_ticket_category(text: str) -> str:
    """Classifies a support ticket into: billing, shipping, bug, or other."""
    CURRENT_TICKET_TOOLS.append("classify_ticket_category")
    print(f"  -> Tool: classify_ticket_category(text='{text[:45]}...')")
    t = text.lower()
    if any(k in t for k in ["refund", "return", "money back", "charge", "billing", "invoice", "discount", "price"]):
        res = "billing"
    elif any(k in t for k in ["shipping", "shipped", "delivery", "deliver", "package", "order", "track", "arrive"]):
        res = "shipping"
    elif any(k in t for k in ["bug", "crash", "error", "freeze", "login", "broken", "app"]):
        res = "bug"
    else:
        res = "other"
    print(f"  <- Result: {res}")
    return res


def lookup_order_status(order_id: str) -> dict:
    """Looks up order details from the order database using the order ID."""
    CURRENT_TICKET_TOOLS.append("lookup_order_status")
    print(f"  -> Tool: lookup_order_status(order_id='{order_id}')")
    order = ORDERS_DB.get(order_id.strip().upper())
    if not order:
        res = {"found": False, "message": f"Order ID '{order_id}' was not found in the system."}
    else:
        res = {"found": True, "details": order}
    print(f"  <- Result: {res}")
    return res


def check_refund_eligibility(order_id: str) -> dict:
    """Checks whether an order is eligible for a refund based on delivery status and 30-day policy."""
    CURRENT_TICKET_TOOLS.append("check_refund_eligibility")
    print(f"  -> Tool: check_refund_eligibility(order_id='{order_id}')")
    order = ORDERS_DB.get(order_id.strip().upper())
    if not order:
        res = {"eligible": False, "reason": f"Order ID '{order_id}' does not exist."}
    elif order["status"] != "Delivered":
        res = {"eligible": False, "reason": "Order has not been delivered yet."}
    elif order["days_since_delivery"] > 30:
        res = {"eligible": False, "reason": f"Delivered {order['days_since_delivery']} days ago (exceeds 30-day window)."}
    else:
        res = {"eligible": True, "reason": f"Delivered {order['days_since_delivery']} days ago (within 30-day window)."}
    print(f"  <- Result: {res}")
    return res


def search_policy_docs(query: str, top_k: int = 3) -> list[dict]:
    """Searches company policy documents using semantic similarity to retrieve exact policy rules and source IDs."""
    CURRENT_TICKET_TOOLS.append("search_policy_docs")
    print(f"  -> Tool: search_policy_docs(query='{query}', top_k={top_k})")
    if not POLICY_INDEX:
        return [{"chunk_id": "NONE", "score": 0.0, "text": "No policy documents available."}]

    query_vec = get_embedding(query)
    scored_chunks = []

    for item in POLICY_INDEX:
        score = cosine_similarity(query_vec, item["embedding"])
        scored_chunks.append({
            "chunk_id": item["chunk_id"],
            "similarity_score": round(score, 4),
            "policy_text": item["text"],
        })

    scored_chunks.sort(key=lambda x: x["similarity_score"], reverse=True)
    top_results = scored_chunks[:top_k]
    cited = [f"{r['chunk_id']} (score={r['similarity_score']})" for r in top_results]
    print(f"  <- Retrieved Chunks: {cited}")
    return top_results


TOOLS = [
    classify_ticket_category,
    lookup_order_status,
    check_refund_eligibility,
    search_policy_docs,
]

SYSTEM_PROMPT = """
You are TicketPilot, an accurate customer support triage agent.
Follow these strict rules for every support ticket:
1. Always call `classify_ticket_category` first to categorize the ticket.
2. If an order ID is mentioned, call `lookup_order_status`. If the customer asks for a refund or return, also call `check_refund_eligibility`.
3. Whenever a ticket asks about refunds, returns, shipping timelines, lost packages, warranties, escalations, discounts, price-matching, or ANY company rule/policy, you MUST call `search_policy_docs` BEFORE drafting your reply.
4. Ground every policy statement strictly in the text returned by `search_policy_docs`.
5. CRITICAL HONESTY RULE: If the retrieved policy chunks do NOT contain an answer to the customer's policy question (for example, student discounts or price matching), explicitly state that you cannot confirm that policy and offer to escalate to a human specialist. NEVER invent or guess a policy rule.
6. Format your final response clearly using these exact three lines:
Category: <category>
Policy Sources Used: <comma-separated chunk_ids from search_policy_docs, or None>
Draft Reply: <polite, policy-grounded reply to the customer>
"""


def process_ticket(ticket: dict):
    global CURRENT_TICKET_TOOLS
    CURRENT_TICKET_TOOLS = []

    print("\n" + "=" * 65)
    print(f"TICKET {ticket['id']} | {ticket['subject']}")
    print("=" * 65)

    user_message = (
        f"Ticket ID: {ticket['id']}\n"
        f"Customer Email: {ticket['customer_email']}\n"
        f"Subject: {ticket['subject']}\n"
        f"Order ID: {ticket.get('order_id')}\n"
        f"Message: {ticket['body']}"
    )

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=TOOLS,
        temperature=0.1,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(maximum_remote_calls=MAX_ROUNDS),
    )

    response = client.models.generate_content(
        model=CHAT_MODEL,
        contents=user_message,
        config=config,
    )

    print(f"\nTools Called ({len(CURRENT_TICKET_TOOLS)}): {CURRENT_TICKET_TOOLS}")
    print("\n===== FINAL POLICY-GROUNDED OUTPUT =====")
    print(response.text.strip())


if __name__ == "__main__":
    with open("tickets.json", "r", encoding="utf-8") as f:
        tickets = json.load(f)

    # Run 6 representative tickets covering shipping, eligible refund, expired refund,
    # bug, billing escalation, and uncovered policy ("cannot confirm")
    demo_ids = {"T-01", "T-02", "T-03", "T-05", "T-06", "T-11"}
    demo_tickets = [t for t in tickets if t["id"] in demo_ids]

    for ticket in demo_tickets:
        process_ticket(ticket)
        time.sleep(3)