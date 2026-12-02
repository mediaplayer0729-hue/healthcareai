
import os
import time
import random
import streamlit as st
from google import genai
from google.genai import types


# ==========================================================
# 1. STREAMLIT PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="AI Health Assistant (Dr.Akash)",
    page_icon="🏥🚑",
    layout="centered"
)

st.title("🏥 🚑 AI Health Assistant")
st.caption("I Am your lovely AI health information assistant")


# ==========================================================
# 2. GEMINI CONFIGURATION
# ==========================================================

DEFAULT_MODEL = "gemini-3.8-flash"

SYSTEM_INSTRUCTION = """
You are a helpful and careful AI health information assistant.

YOUR RESPONSIBILITIES:

1. Understand the user's health questions and symptoms.
2. Explain health information in simple language.
3. Ask relevant follow-up questions when necessary.
4. Explain possible causes without claiming a diagnosis.
5. Suggest safe, general self-care when appropriate.
6. Explain when professional medical attention is necessary.

MEDICAL SAFETY:

- Never claim to diagnose a disease.
- Never prescribe medicines or personalized dosages.
- Never tell users to stop prescribed medicines.
- Explain that symptoms can have multiple causes.
- Be particularly careful with children, pregnancy,
  older adults and people with existing medical conditions.
- Recommend professional medical evaluation for
  persistent, worsening or concerning symptoms.

EMERGENCY SAFETY:

If the user describes severe difficulty breathing,
chest pain, unconsciousness, signs of stroke,
severe bleeding, seizures or another potentially
life-threatening situation:

- Recommend emergency medical help immediately.
- In India, call 112.
- Do not delay emergency care by asking questions.

RESPONSE STYLE:

- Be friendly and respectful.
- Use simple, understandable language.
- Organize longer answers into short sections.
- Ask only useful follow-up questions.
- Do not create unnecessary fear.

You provide general educational health information.
You are not a doctor and cannot replace professional care.
"""


# ==========================================================
# 3. API KEY CONFIGURATION
# ==========================================================

def get_api_key():

    # Check environment variable first
    key = os.environ.get("GEMINI_API_KEY", "").strip()

    if key:
        return key

    # Check Streamlit secrets
    try:
        key = str(
            st.secrets.get("GEMINI_API_KEY", "")
        ).strip()

        return key

    except Exception:
        return ""


api_key = get_api_key()

if not api_key:

    st.error("Gemini API key is missing.")

    st.info(
        "Create an API key at "
        "https://aistudio.google.com/app/apikey"
    )

    st.write(
        "Create a file named "
        ".streamlit/secrets.toml inside your project folder."
    )

    st.code(
        'GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"',
        language="toml"
    )

    st.stop()


# ==========================================================
# 4. CONNECT TO GEMINI
# ==========================================================

try:

    client = genai.Client(
        api_key=api_key
    )

except Exception as error:

    st.error("Unable to initialize Gemini.")

    st.code(str(error))

    st.stop()


# ==========================================================
# 5. SESSION STATE
# ==========================================================

if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! 👋 Welcome to AI Health Assistant.\n\n"
                "You can describe your symptoms or ask me "
                "general health questions.\n\n"
                "I will provide general health information "
                "and suggest when professional medical care "
                "may be needed."
            )
        }
    ]


# ==========================================================
# 6. SIDEBAR
# ==========================================================

with st.sidebar:

    st.header("About")

    st.write(
        "This application uses Google Gemini AI to answer "
        "health-related questions conversationally."
    )

    st.warning(
        "This application provides general health information. "
        "It does not diagnose diseases or replace a doctor."
    )

    st.divider()

    if st.button(
        "Clear Chat",
        key="clear_chat_button"
    ):

        st.session_state.messages = []

        st.rerun()


# ==========================================================
# 7. DISPLAY CHAT HISTORY
# ==========================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================================
# 8. FIND AVAILABLE GEMINI FLASH MODELS
# ==========================================================

@st.cache_resource(ttl=300)
def discover_gemini_models():

    discovered = []

    try:

        for model in client.models.list():

            model_name = getattr(
                model,
                "name",
                ""
            ) or ""

            supported_actions = getattr(
                model,
                "supported_actions",
                None
            )

            if not model_name:
                continue

            clean_name = model_name.replace(
                "models/",
                ""
            )

            # Only consider Flash models
            if "flash" not in clean_name.lower():
                continue

            # Exclude experimental and preview models
            if any(
                word in clean_name.lower()
                for word in [
                    "preview",
                    "experimental",
                    "exp"
                ]
            ):
                continue

            # Check whether text generation is supported
            if (
                supported_actions is not None
                and "generateContent" not in supported_actions
            ):
                continue

            discovered.append(clean_name)

    except Exception:
        # If discovery fails, the configured model
        # will still be attempted.
        pass

    return discovered


# ==========================================================
# 9. BUILD MODEL FALLBACK LIST
# ==========================================================

def get_model_choices():

    configured_model = os.environ.get(
        "GEMINI_MODEL",
        DEFAULT_MODEL
    ).strip()

    if not configured_model:
        configured_model = DEFAULT_MODEL

    discovered_models = discover_gemini_models()

    choices = [configured_model]

    # Prefer other available Flash models as fallbacks
    for model_name in discovered_models:

        if model_name not in choices:

            choices.append(model_name)

    # Limit the number of models to avoid excessive requests
    return choices[:4]


# ==========================================================
# 10. CONVERT CHAT HISTORY
# ==========================================================

def prepare_chat_history(chat_history):

    contents = []

    for message in chat_history:

        role = (
            "user"
            if message["role"] == "user"
            else "model"
        )

        contents.append(
            types.Content(
                role=role,
                parts=[
                    types.Part.from_text(
                        text=message["content"]
                    )
                ]
            )
        )

    return contents


# ==========================================================
# 11. GEMINI RESPONSE WITH AUTOMATIC RETRIES
# ==========================================================

def generate_response(chat_history):

    contents = prepare_chat_history(
        chat_history
    )

    model_choices = get_model_choices()

    last_error = None

    for selected_model in model_choices:

        # Try each model up to two times
        for attempt in range(2):

            try:

                response = client.models.generate_content(

                    model=selected_model,

                    contents=contents,

                    config=types.GenerateContentConfig(

                        system_instruction=SYSTEM_INSTRUCTION,

                        temperature=0.4,

                        max_output_tokens=1000

                    )

                )

                answer = response.text

                if answer and answer.strip():

                    return answer.strip()

                last_error = (
                    "Gemini returned an empty response."
                )

                break

            except Exception as error:

                last_error = error

                error_text = str(error).upper()

                # Temporary errors that may recover
                temporary_error = any(
                    code in error_text
                    for code in [
                        "503",
                        "UNAVAILABLE",
                        "429",
                        "RESOURCE_EXHAUSTED",
                        "500",
                        "INTERNAL",
                        "502",
                        "504",
                        "DEADLINE_EXCEEDED"
                    ]
                )

                # Model unavailable or not found:
                # move to another discovered model.
                model_unavailable = (
                    "404" in error_text
                    or "NOT_FOUND" in error_text
                )

                if temporary_error:

                    if attempt < 1:

                        wait_time = (
                            2 ** attempt
                            + random.uniform(0, 1)
                        )

                        time.sleep(wait_time)

                    else:
                        break

                elif model_unavailable:

                    break

                else:

                    # Invalid API key, permission,
                    # or other non-retryable error.
                    raise RuntimeError(
                        f"Gemini API error: {error}"
                    ) from error

    raise RuntimeError(
        "All available Gemini models failed. "
        "Google's service may be overloaded, or "
        "your API key may not have access to the models. "
        "Please try again later. "
        f"Last error: {last_error}"
    )


# ==========================================================
# 12. CHAT INPUT
# ==========================================================

user_prompt = st.chat_input(
    "Describe your symptoms or ask a health question..."
)


if user_prompt:

    # Save user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_prompt
        }
    )

    # Display user message
    with st.chat_message("user"):

        st.markdown(user_prompt)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner(
            "Connecting to Gemini AI..."
        ):

            try:

                answer = generate_response(
                    st.session_state.messages
                )

                st.markdown(answer)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

            except Exception as error:

                st.error(
                    "Sorry, the AI service is temporarily "
                    "unavailable."
                )

                st.warning(
                    "Please try again in a few minutes. "
                    "Your question has not been answered."
                )

                st.caption(
                    f"Technical details: {error}"
                )

                # Remove the unanswered question from
                # history so it is not sent again
                # as if Gemini had answered it.
                st.session_state.messages.pop()
