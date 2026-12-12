
from pydantic import BaseModel, Field


# Incoming request
class ReviewRequest(BaseModel):
    reviews: list[str] = Field(min_length=1)


# Gemini's response for one review
class Sentiment(BaseModel):
    label: str
    score: int


# API response for one review
class ReviewResult(BaseModel):
    id: int
    text: str
    label: str
    score: int


# API response for multiple reviews
class AnalysisResponse(BaseModel):
    results: list[ReviewResult]
    total_reviews: int
