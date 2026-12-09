
# TICKETPILOT - AI ORDER SUPPORT AGENT

# Demo order database
orders = {
    "A123": {
        "customer": "Arun",
        "status": "Shipped",
        "product": "Wireless Headphones",
        "carrier": "BlueDart",
        "tracking_id": "BD12345",
        "estimated_delivery": "12 December 2026",
        "last_update": "Package departed Chennai hub"
    },

    "B456": {
        "customer": "Priya",
        "status": "Processing",
        "product": "Smart Watch",
        "carrier": "Delhivery",
        "tracking_id": "DL45678",
        "estimated_delivery": "14 December 2026",
        "last_update": "Order confirmed"
    },

    "C789": {
        "customer": "Rahul",
        "status": "Delivered",
        "product": "Laptop Stand",
        "carrier": "BlueDart",
        "tracking_id": "BD78901",
        "estimated_delivery": "8 December 2026",
        "last_update": "Package delivered successfully"
    },

    "D101": {
        "customer": "Sneha",
        "status": "Out for delivery",
        "product": "Mechanical Keyboard",
        "carrier": "DTDC",
        "tracking_id": "DT10123",
        "estimated_delivery": "9 December 2026",
        "last_update": "Package is out for delivery"
    },

    "E202": {
        "customer": "Karthik",
        "status": "Cancelled",
        "product": "Bluetooth Speaker",
        "carrier": "Not assigned",
        "tracking_id": "N/A",
        "estimated_delivery": "N/A",
        "last_update": "Order cancelled"
    },

    "F303": {
        "customer": "Meera",
        "status": "Shipped",
        "product": "Fitness Band",
        "carrier": "Delhivery",
        "tracking_id": "DL30345",
        "estimated_delivery": "13 December 2026",
        "last_update": "Package reached sorting facility"
    }
}


# Tool function for Gemini
def lookup_order_status(order_id: str) -> dict:
    order_id = order_id.strip().upper()

    if order_id in orders:
        return {
            "success": True,
            "order_id": order_id,
            "order_details": orders[order_id]
        }

    return {
        "success": False,
        "order_id": order_id,
        "error": "Order not found. Please verify the order ID."
    }


# Local testing
if __name__ == "__main__":

    print("\n===== TICKETPILOT ORDER SUPPORT =====")

    order_id = input("\nEnter Order ID: ")

    result = lookup_order_status(order_id)

    if result["success"]:
        print("\nORDER FOUND!")
        print("------------------------------")

        for key, value in result["order_details"].items():
            print(key.replace("_", " ").title() + ":", value)

    else:
        print("\nORDER NOT FOUND!")
        print(result["error"])
