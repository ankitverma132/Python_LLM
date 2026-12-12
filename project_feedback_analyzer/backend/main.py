
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from backend.models import (
    ReviewRequest,
    ReviewResult,
    AnalysisResponse
)

from backend.database import (
    create_table,
    save_review,
    get_all_reviews
)

from backend.services.sentiment_service import analyze_review


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield


app = FastAPI(
    title="Customer Feedback Analyzer",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "message": "Customer Feedback Analyzer API is running"
    }


# Analyse multiple reviews
@app.post("/analyze", response_model=AnalysisResponse)
def analyze_reviews(request: ReviewRequest):

    results = []

    for review_text in request.reviews:

        review_text = review_text.strip()

        if not review_text:
            continue

        try:
            # 1. Analyse review using Gemini
            sentiment = analyze_review(review_text)

            # 2. Save result in database
            review_id = save_review(
                review_text,
                sentiment.label,
                sentiment.score
            )

            # 3. Prepare API response
            result = ReviewResult(
                id=review_id,
                text=review_text,
                label=sentiment.label,
                score=sentiment.score
            )

            results.append(result)

        except Exception:
            raise HTTPException(
                status_code=502,
                detail="Sentiment analysis failed. Please try again."
            )

    if not results:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least one non-empty review."
        )

    return AnalysisResponse(
        results=results,
        total_reviews=len(results)
    )


# Retrieve previously saved reviews
@app.get("/reviews")
def fetch_reviews():

    rows = get_all_reviews()

    return {
        "reviews": [
            {
                "id": row[0],
                "text": row[1],
                "label": row[2],
                "score": row[3]
            }
            for row in rows
        ]
    }
