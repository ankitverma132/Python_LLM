
import streamlit as st
import requests

# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="Customer Feedback Analyzer",
    page_icon="📊",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

# -----------------------------
# Custom CSS
# -----------------------------
st.markdown("""
<style>
    .stApp {
        background-color: #111827;
        color: #f9fafb;
    }

    h1, h2, h3, p, label {
        color: #f9fafb !important;
    }

    .stTextArea textarea {
        background-color: #1f2937;
        color: white;
        border: 1px solid #374151;
        border-radius: 10px;
    }

    div.stButton > button {
        background-color: #2563eb;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 25px;
        font-weight: bold;
    }

    div.stButton > button:hover {
        background-color: #1d4ed8;
        color: white;
    }

    .review-card {
        background-color: #1f2937;
        border: 1px solid #374151;
        padding: 18px;
        border-radius: 12px;
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------
# Application heading
# -----------------------------
st.title("📊 Customer Feedback Analyzer")

st.write(
    "Analyze customer reviews using AI and understand "
    "what your customers are saying."
)

st.divider()


# -----------------------------
# User input
# -----------------------------
st.subheader("Enter Customer Reviews")

st.caption("Enter one customer review per line.")

review_input = st.text_area(
    "Customer Reviews",
    height=200,
    placeholder="""The food was delicious but delivery took over an hour.
Amazing taste and the order arrived hot and early.
Prices have gone up too much for the same small portion.
Service was rude when I called about my order."""
)

# -----------------------------
# Analyze button
# -----------------------------
if st.button("🔍 Analyze Reviews", use_container_width=True):

    reviews = [
        review.strip()
        for review in review_input.splitlines()
        if review.strip()
    ]

    if not reviews:
        st.warning("Please enter at least one review.")

    else:
        try:
            with st.spinner("Analyzing reviews using Gemini..."):

                response = requests.post(
                    f"{API_URL}/analyze",
                    json={"reviews": reviews},
                    timeout=120
                )

                response.raise_for_status()

                data = response.json()

                st.session_state["analysis_results"] = data

        except requests.exceptions.ConnectionError:
            st.error(
                "Cannot connect to FastAPI. "
                "Please check whether the backend is running."
            )

        except requests.exceptions.Timeout:
            st.error("The request timed out. Please try again.")

        except requests.exceptions.HTTPError as e:
            st.error(f"Backend error: {e.response.text}")

        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {str(e)}")


# -----------------------------
# Display analysis results
# -----------------------------
if "analysis_results" in st.session_state:

    data = st.session_state["analysis_results"]
    results = data["results"]

    st.divider()
    st.subheader("Analysis Results")

    # Summary metrics
    positive = sum(
        1 for r in results if r["label"].lower() == "positive"
    )

    negative = sum(
        1 for r in results if r["label"].lower() == "negative"
    )

    neutral = sum(
        1 for r in results if r["label"].lower() == "neutral"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Reviews", data["total_reviews"])
    col2.metric("Positive", positive)
    col3.metric("Negative", negative)
    col4.metric("Neutral", neutral)

    st.divider()

    # Individual review results
    st.subheader("Individual Review Analysis")

    for result in results:

        label = result["label"].lower()

        if label == "positive":
            emoji = "🟢"
        elif label == "negative":
            emoji = "🔴"
        else:
            emoji = "🟡"

        with st.container(border=True):

            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(result["text"])

            with col2:
                st.write(f"{emoji} **{label.capitalize()}**")
                st.write(f"Score: {result['score']}/5")
                
    st.success("Analysis completed successfully!")




# -----------------------------
# Review History
# -----------------------------

st.divider()
st.subheader("📚 Review History")

if st.button("🔄 Refresh Review History"):

    try:
        with st.spinner("Fetching review history..."):

            response = requests.get(
                f"{API_URL}/reviews",
                timeout=30
            )

            response.raise_for_status()

            history_data = response.json()

            st.session_state["review_history"] = history_data["reviews"]

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to FastAPI backend.")

    except requests.exceptions.Timeout:
        st.error("Request timed out. Please try again.")

    except requests.exceptions.RequestException as e:
        st.error(f"Failed to fetch review history: {str(e)}")


# Display review history
if "review_history" in st.session_state:

    history = st.session_state["review_history"]

    if not history:
        st.info("No review history found. Analyze some reviews first.")

    else:
        st.write(f"Total saved reviews: {len(history)}")

        for review in history:

            label = review["label"].lower()

            if label == "positive":
                emoji = "🟢"
            elif label == "negative":
                emoji = "🔴"
            else:
                emoji = "🟡"

            with st.container(border=True):

                col1, col2, col3 = st.columns([4, 2, 1])

                with col1:
                    st.write(review["text"])

                with col2:
                    st.write(f"{emoji} **{label.capitalize()}**")

                with col3:
                    st.write(f"Score: {review['score']}/5")


