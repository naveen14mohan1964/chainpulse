"""
Gemini AI Client — wraps google-genai SDK, loads API key from .env
"""
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

_client = None

def get_client():
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env")
        _client = genai.Client(api_key=api_key)
    return _client


def generate(prompt, model="gemini-flash-latest"):
    client = get_client()
    response = client.models.generate_content(
        model=model,
        contents=prompt
    )
    return response.text


if __name__ == "__main__":
    result = generate("Say 'ChainPulse AI connection successful' and nothing else.")
    print(result)