
import os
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


# 2. Demo order database
orders = {
    "A123": {
        "customer": "Arun",
        "product": "Wireless Headphones",
        "status": "Shipped",
        "carrier": "BlueDart",
        "tracking_id": "BD12345"
    },
    "B456": {
        "customer": "Priya",
        "product": "Smart Watch",
        "status": "Processing",
        "carrier": "Delhivery",
        "tracking_id": "DL45678"
    },
    "C789": {
        "customer": "Rahul",
        "product": "Laptop Stand",
        "status": "Delivered",
        "carrier": "BlueDart",
        "tracking_id": "BD78901"
    },
    "D101": {
        "customer": "Sneha",
        "product": "Mechanical Keyboard",
        "status": "Out for delivery",
        "carrier": "DTDC",
        "tracking_id": "DT10123"
    },
    "E202": {
        "customer": "Karthik",
        "product": "Bluetooth Speaker",
        "status": "Cancelled",
        "carrier": "Not assigned",
        "tracking_id": "N/A"
    },
    "F303": {
        "customer": "Meera",
        "product": "Fitness Band",
        "status": "Shipped",
        "carrier": "Delhivery",
        "tracking_id": "DL30345"
    }
}


# 3. Python tool function
def lookup_order_status(order_id: str) -> dict:
    order_id = order_id.strip().upper()

    if order_id in orders:
        return {
            "success": True,
            "order_id": order_id,
            "details": orders[order_id]
        }

    return {
        "success": False,
        "error": "Order not found"
    }


# 4. Define the tool schema
order_tool = types.FunctionDeclaration(
    name="lookup_order_status",
    description="Look up the current shipping status and details of an order using its order ID.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The customer's order ID, such as A123"
            }
        },
        "required": ["order_id"]
    }
)

tool = types.Tool(
    function_declarations=[order_tool]
)


# 5. Ask the user
print("\n===== TICKETPILOT AI SUPPORT =====")

question = input("\nYou: ")

user_content = types.Content(
    role="user",
    parts=[types.Part.from_text(text=question)]
)


# 6. Send request to Gemini
response = client.models.generate_content(
    model=MODEL,
    contents=[user_content],
    config=types.GenerateContentConfig(
        tools=[tool],
        system_instruction=(
            "You are TicketPilot, an order support assistant. "
            "Use lookup_order_status whenever a customer asks about "
            "an order. Never invent order information."
        )
    )
)


# 7. Inspect the raw tool call
print("\n===== RAW MODEL RESPONSE =====")
print(response)

if not response.function_calls:
    print("\nAI Response:", response.text)
    raise SystemExit

function_call = response.function_calls[0]

print("\n===== TOOL CALL DETECTED =====")
print("Function:", function_call.name)
print("Arguments:", function_call.args)


# 8. Execute the Python function
if function_call.name == "lookup_order_status":

    result = lookup_order_status(
        **dict(function_call.args)
    )

    print("\n===== PYTHON TOOL RESULT =====")
    print(result)

else:
    raise ValueError("Unknown function requested")


# 9. Send the result back to Gemini
function_response = types.Part.from_function_response(
    name=function_call.name,
    response={"result": result}
)

tool_content = types.Content(
    role="user",
    parts=[function_response]
)

final_response = client.models.generate_content(
    model=MODEL,
    contents=[
        user_content,
        response.candidates[0].content,
        tool_content
    ],
    config=types.GenerateContentConfig(
        tools=[tool]
    )
)


# 10. Display final answer
print("\n===== TICKETPILOT FINAL RESPONSE =====")
print(final_response.text)
