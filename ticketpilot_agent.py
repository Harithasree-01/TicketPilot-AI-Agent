import os
import json
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)
MODEL = "gemini-3.5-flash-lite"

# --- PART 1: FAKE DATABASE ---
orders = {
    "A123": {
        "customer": "Arun",
        "product": "Wireless Headphones",
        "status": "Shipped",
        "days_since_delivery": 0
    },
    "B456": {
        "customer": "Priya",
        "product": "Mechanical Keyboard",
        "status": "Delivered",
        "days_since_delivery": 4
    },
    "C789": {
        "customer": "Meera",
        "product": "Smartwatch",
        "status": "Delivered",
        "days_since_delivery": 45
    },
    "D101": {
        "customer": "Rahul",
        "product": "USB-C Hub",
        "status": "Delivered",
        "days_since_delivery": 12
    }
}

# --- PART 2: THE 3 TOOLS ---

# Tool 1: Checks order status
def lookup_order_status(order_id: str) -> dict:
    """Looks up order details and shipping status using an order ID."""
    clean_id = order_id.strip().upper()
    if clean_id in orders:
        return {"found": True, "details": orders[clean_id]}
    return {"found": False, "error": "Order ID not found"}


# Tool 2: Sorts the ticket into a category
def classify_ticket_category(text: str) -> str:
    """Classifies ticket text into billing, shipping, bug, or other."""
    t = text.lower()
    if "refund" in t or "money back" in t or "charge" in t or "billing" in t or "invoice" in t:
        return "billing"
    if "shipping" in t or "where is" in t or "track" in t or "delivery" in t or "package" in t:
        return "shipping"
    if "crash" in t or "error" in t or "bug" in t or "freeze" in t or "login" in t:
        return "bug"
    return "other"


# Tool 3: Checks if the order can be refunded
def check_refund_eligibility(order_id: str) -> dict:
    """Checks if an order is eligible for a refund (must be Delivered within 30 days)."""
    clean_id = order_id.strip().upper()
    if clean_id not in orders:
        return {"eligible": False, "reason": "Order not found."}

    order = orders[clean_id]
    if order["status"] != "Delivered":
        return {"eligible": False, "reason": "Order has not been delivered yet."}
    if order["days_since_delivery"] > 30:
        return {"eligible": False, "reason": "More than 30 days have passed since delivery."}

    return {"eligible": True, "reason": "Delivered within the last 30 days."}


# --- PART 3: REGISTER ALL 3 TOOLS & SYSTEM PROMPT ---
TOOLS = [lookup_order_status, classify_ticket_category, check_refund_eligibility]

TOOL_MAP = {
    "lookup_order_status": lookup_order_status,
    "classify_ticket_category": classify_ticket_category,
    "check_refund_eligibility": check_refund_eligibility,
}

SYSTEM_PROMPT = """
You are TicketPilot, an automated customer support triage agent.
Your job is to read a support ticket, gather all needed context via tools, and then write a short reply.

Rules:
1. Always call `classify_ticket_category` first to categorize the ticket.
2. If an order ID is present, call `lookup_order_status` to check the order details.
3. Always call `check_refund_eligibility` before replying to any customer asking for a refund or return.
4. Never invent order information or refund policies. Only use tool outputs.
5. Once you have gathered all needed info, stop calling tools and output ONLY:
   Category: <category>
   Draft Reply: <short, polite reply to the customer>
"""


# --- PART 4: MULTI-ROUND AGENT LOOP + SAFETY CAP ---
def process_ticket(ticket: dict):
    print("\n" + "=" * 60)
    print(f"TICKET {ticket['id']} | {ticket['subject']}")
    print("=" * 60)

    ticket_text = (
        f"Customer Email: {ticket['customer_email']}\n"
        f"Subject: {ticket['subject']}\n"
        f"Body: {ticket['body']}\n"
        f"Order ID: {ticket['order_id']}"
    )

    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=ticket_text)]
        )
    ]

    MAX_ROUNDS = 5
    rounds = 0
    tools_called = []

    while rounds < MAX_ROUNDS:
        rounds += 1

        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                tools=TOOLS,
                system_instruction=SYSTEM_PROMPT,
                temperature=0.2,
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)
            )
        )

        contents.append(response.candidates[0].content)

        if not response.function_calls:
            print(f"\nTools Called ({len(tools_called)}): {tools_called}")
            print(f"\n===== FINAL TRIAGE OUTPUT =====\n{response.text}")
            return

        tool_response_parts = []
        for function_call in response.function_calls:
            fn_name = function_call.name
            fn_args = dict(function_call.args)
            tools_called.append(fn_name)

            print(f"[Round {rounds}] -> Calling {fn_name}({fn_args})")

            result = TOOL_MAP[fn_name](**fn_args)
            print(f"[Round {rounds}] <- Result: {result}")

            tool_response_parts.append(
                types.Part.from_function_response(
                    name=fn_name,
                    response={"result": result}
                )
            )

        contents.append(
            types.Content(
                role="user",
                parts=tool_response_parts
            )
        )

    print(f"\n⚠️ WARNING: Safety cap reached ({MAX_ROUNDS} rounds) for {ticket['id']}. Stopping loop!")


# --- PART 5: RUN ON ALL TICKETS IN tickets.json ---
if __name__ == "__main__":
    with open("tickets.json", "r") as f:
        tickets = json.load(f)

    for ticket in tickets:
        process_ticket(ticket)
        time.sleep(2)