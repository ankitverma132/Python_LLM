import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

try:
    from google import genai
except ImportError:
    genai = None


st.set_page_config(page_title="Memory Chatbot", page_icon="🤖", layout="wide")
st.title("🤖 Chatbot with Memory")
st.caption("The chatbot remembers messages during this browser session.")

api_key = os.getenv("GOOGLE_API_KEY")
try:
    if not api_key:
        api_key = st.secrets["GOOGLE_API_KEY"]
except (KeyError, FileNotFoundError, AttributeError):
    api_key = None

with st.sidebar:
    st.header("Chat settings")
    model_name = st.selectbox(
        "Model",
        ["gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-2.5-flash-lite"],
    )
    system_prompt = st.text_area(
        "System instructions",
        value="You are a helpful, friendly AI assistant.",
        height=100,
    )

    st.divider()
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat = None
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


def show_api_error(error):
    message = str(error)
    lower_message = message.lower()

    if "api key" in lower_message or "api_key" in lower_message or "unauthenticated" in lower_message:
        st.error("The Google AI API key is invalid or missing permissions.", icon="🔑")
    elif "quota" in lower_message or "resource exhausted" in lower_message or "429" in lower_message:
        st.error("The API quota has been reached. Wait and try again, or check your Google AI plan.", icon="⏳")
    elif "404" in lower_message or "not found" in lower_message:
        st.error("The selected Gemini model is unavailable.", icon="⚠️")
    elif "permission" in lower_message or "403" in lower_message:
        st.error("This API key does not have permission to use Gemini.", icon="🚫")
    elif "timeout" in lower_message or "timed out" in lower_message:
        st.error("The request timed out. Check your internet connection and try again.", icon="🌐")
    elif "connection" in lower_message or "network" in lower_message:
        st.error("Could not connect to Google AI. Check your internet connection.", icon="🌐")
    else:
        st.error("The chatbot could not generate a response.", icon="❌")

    with st.expander("Technical details"):
        st.code(message)


if prompt := st.chat_input("Ask me anything..."):
    if genai is None:
        st.error("The google-genai package is missing. Install dependencies with `pip install -r requirements.txt`.", icon="📦")
    elif not api_key:
        st.error("Add GOOGLE_API_KEY to the environment or `.streamlit/secrets.toml`.", icon="🔑")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    client = genai.Client(api_key=api_key)

                    if st.session_state.get("chat") is None:
                        st.session_state.chat = client.chats.create(
                            model=model_name,
                            config={"system_instruction": system_prompt},
                        )

                    response = st.session_state.chat.send_message(prompt)
                    answer = getattr(response, "text", None)

                    if not answer:
                        st.warning("Gemini returned an empty response. Please try again.", icon="🤔")
                    else:
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as exc:
                    show_api_error(exc)
