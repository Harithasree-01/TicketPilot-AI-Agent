
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("API key not found!")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Use a lighter fallback model
MODEL = "gemini-3.5-flash-lite"

# Retry settings
max_attempts = 3

for attempt in range(max_attempts):
    try:
        print(f"\nConnecting to Gemini... Attempt {attempt + 1}")

        response = client.models.generate_content(
            model=MODEL,
            contents="Introduce yourself as TicketPilot AI in one sentence."
        )

        print("\n===== TICKETPILOT AI =====")
        print(response.text)
        break

    except errors.ServerError as e:
        if attempt < max_attempts - 1:
            wait_time = 2 ** (attempt + 1)
            print(f"Gemini is temporarily unavailable: {e}")
            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)
        else:
            print("\nGemini is still unavailable after 3 attempts.")
            print("Please try again later.")

