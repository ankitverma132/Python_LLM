import os

import streamlit as st

try:
    from google import genai
except ImportError:
    genai = None


st.set_page_config(page_title="Recipe Generator", page_icon="🍲", layout="wide")

st.title("🍲 Recipe Generator")
st.write("Enter ingredients and let Gemini create a recipe for you.")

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
    api_key = st.text_input("Google AI API key", type="password")

ingredients_text = st.text_area(
    "Ingredients",
    placeholder="Tomatoes, lentils, onion, jeera, salt",
    height=140,
)

extra_notes = st.text_input("Extra notes", placeholder="Less spicy, one-pot meal")


def get_api_key():
    key = api_key or os.getenv("GOOGLE_API_KEY")
    if key:
        return key
    try:
        return st.secrets["GOOGLE_API_KEY"]
    except Exception:
        return None


def find_available_model(client):
    preferred = [
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.0-flash",
        "gemini-flash-latest",
    ]

    try:
        available = []
        for model in client.models.list():
            name = getattr(model, "name", "")
            methods = getattr(model, "supported_actions", None)
            if methods is None:
                methods = getattr(model, "supported_generation_methods", [])

            if "gemini" not in name.lower():
                continue
            if "generateContent" not in methods and "generate_content" not in methods:
                continue

            short_name = name.rsplit("/", 1)[-1]
            if short_name not in available:
                available.append(short_name)

        ordered = [name for name in preferred if name in available]
        ordered.extend(name for name in available if name not in ordered)
        return ordered
    except Exception:
        return preferred


if st.button("Generate Recipe", type="primary", use_container_width=True):
    ingredients = [
        item.strip()
        for item in ingredients_text.replace("\n", ",").split(",")
        if item.strip()
    ]

    if not ingredients:
        st.warning("Please enter at least one ingredient.")
    else:
        key = get_api_key()
        if genai is None:
            st.error("google-genai is not installed. Run: pip install -r requirements.txt")
        elif not key:
            st.error("Enter a Google AI API key in the sidebar or set GOOGLE_API_KEY.")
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
                    client = genai.Client(api_key=key)
                    response = None
                    model_errors = []

                    for model_name in find_available_model(client):
                        try:
                            response = client.models.generate_content(
                                model=model_name,
                                contents=prompt,
                            )
                            break
                        except Exception as exc:
                            model_errors.append(f"{model_name}: {exc}")

                    if response is None:
                        st.error("No accessible Gemini model could generate the recipe.")
                        with st.expander("Model details"):
                            st.code("\n".join(model_errors[-5:]))
                    else:
                        st.markdown("### Your Recipe")
                        st.markdown(response.text)
                except Exception as exc:
                    message = str(exc)
                    if "API key" in message or "API_KEY" in message:
                        st.error("The API key is invalid or missing permissions.")
                    else:
                        st.error(f"Could not generate the recipe: {message}")
