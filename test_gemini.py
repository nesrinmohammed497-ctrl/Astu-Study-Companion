
from dotenv import load_dotenv
from google import genai
import os
import time

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)

for attempt in range(3):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Explain Artificial Intelligence in two simple sentences."
        )

        print("\nGemini Response:")
        print(response.text)
        break

    except Exception as error:
        print(f"Attempt {attempt + 1} failed: {error}")

        if attempt < 2:
            time.sleep(5)
        else:
            print("Gemini is currently unavailable. Try again later.")
