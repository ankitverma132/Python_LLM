import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

try:
    from google import genai
except ImportError:
    genai = None


st.set_page_config(page_title="Recipe Generator", page_icon="🍲", layout="wide")
st.title("🍲 Recipe Generator")
st.write("Enter ingredients and let Gemini create a recipe for you.")

api_key = os.getenv("GOOGLE_API_KEY")
try:
    if not api_key:
        api_key = st.secrets["GOOGLE_API_KEY"]
except (KeyError, FileNotFoundError, AttributeError):
    api_key = None

with st.sidebar:
    st.header("Recipe Details")
    cuisine = st.selectbox(
        "Cuisine",
        ["Any", "Indian", "Italian", "Mexican", "Chinese", "Thai", "Mediterranean", "Japanese"],
    )
    diet = st.selectbox(
        "Diet",
        ["Any", "Vegetarian", "Vegan", "Jain", "Gluten-free", "Keto"],
    )
    servings = st.slider("Servings", 1, 8, 2)
    st.divider()

ingredients_text = st.text_area(
    "Ingredients",
    placeholder="Tomatoes, lentils, onion, jeera, salt",
    height=140,
)
extra_notes = st.text_input("Extra notes", placeholder="Less spicy, one-pot meal")


def show_api_error(error):
    message = str(error)
    lower_message = message.lower()

    if "api key" in lower_message or "api_key" in lower_message or "unauthenticated" in lower_message:
        st.error("Your Google AI API key is invalid or missing permissions.", icon="🔑")
    elif "quota" in lower_message or "resource exhausted" in lower_message or "429" in lower_message:
        st.error("The API quota has been reached. Wait and try again, or check your plan.", icon="⏳")
    elif "404" in lower_message or "not found" in lower_message:
        st.error("The selected Gemini model is unavailable.", icon="⚠️")
    elif "permission" in lower_message or "403" in lower_message:
        st.error("This API key does not have permission to use Gemini.", icon="🚫")
    elif "timeout" in lower_message or "timed out" in lower_message:
        st.error("The request timed out. Check your internet connection.", icon="🌐")
    elif "connection" in lower_message or "network" in lower_message:
        st.error("Could not connect to Google AI.", icon="🌐")
    else:
        st.error("Recipe generation failed due to an unexpected API error.", icon="❌")

    with st.expander("Technical details"):
        st.code(message)


if st.button("Generate Recipe", type="primary", use_container_width=True):
    ingredients = [
        item.strip()
        for item in ingredients_text.replace("\n", ",").split(",")
        if item.strip()
    ]

    if not ingredients:
        st.warning("Please enter at least one ingredient.", icon="🥕")
    elif len(ingredients) > 20:
        st.warning("Please enter no more than 20 ingredients.", icon="🧺")
    elif genai is None:
        st.error("The google-genai package is missing. Install dependencies with `pip install -r requirements.txt`.", icon="📦")
    elif not api_key:
        st.error("Set GOOGLE_API_KEY in the workspace `.env` file.", icon="🔑")
    else:
        prompt = f"""
Generate exactly one complete recipe using these ingredients:
{", ".join(ingredients)}

Cuisine: {cuisine}
Diet: {diet}
Servings: {servings}
Extra preferences: {extra_notes or "None"}

Keep the recipe practical and under 100 words.
Use this format:
### Recipe Name
Short description

**Prep time:**
**Cook time:**
**Servings:** {servings}

**Ingredients:**
- ingredient with quantity

**Instructions:**
1. first step
2. second step

**Tips:**
- one useful tip
"""

        with st.spinner("Generating your recipe..."):
            try:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                )

                if not getattr(response, "text", None):
                    st.warning("Gemini returned an empty response. Try again.", icon="🍽️")
                else:
                    st.markdown("### Your Recipe")
                    st.markdown(response.text)
            except Exception as exc:
                show_api_error(exc)
