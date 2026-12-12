
import os

from google import genai
from google.genai import types

from dotenv import load_dotenv
from backend.models import Sentiment

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def analyze_review(review_text: str) -> Sentiment:

    response = client.models.generate_content(
        model=MODEL,
        contents=(
            "Analyse the sentiment of this customer review. "
            "Label must be positive, negative, or neutral. "
            "Score must be between 1 (very bad) and 5 (very good). "
            f"Customer review: {review_text}"
        ),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Sentiment
        )
    )

    if response.parsed is None:
        raise ValueError("Gemini returned an empty response")

    return response.parsed
