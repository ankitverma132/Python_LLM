from fastapi import FastAPI
from pydantic import BaseModel
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Gemini
client = genai.Client()

# Initialize FastAPI
app = FastAPI()

@app.get("/")
async def read_root():
    return {"Hello": "World"}

class Review(BaseModel):
    text: str

class Sentiment(BaseModel):
    label: str
    score: int

# 3. POST API
@app.post("/sentiment")
def analyze_sentiment(review: Review):

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=(
            "Find the sentiment of this customer review. "
            "label must be 'positive', 'negative', or 'neutral'. "
            "score must be a number from 1 (very bad) to 5 (very good). "
            f"Review: {review.text}"
        ),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Sentiment,
        ),
    )

    # response.parsed is already a Sentiment object
    return response.parsed
