
import streamlit as st
import requests
import html
from datetime import datetime

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="AI Language Translator",
    page_icon="🌍",
    layout="wide"
)

# ---------------- LANGUAGES ----------------

languages = {
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr",
    "French": "fr",
    "Japanese": "ja",
    "Spanish": "es",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Chinese": "zh",
    "Arabic": "ar",
    "Korean": "ko"
}

# ---------------- SESSION STATE ----------------

if "history" not in st.session_state:
    st.session_state.history = []

if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""

if "input_text" not in st.session_state:
    st.session_state.input_text = ""

if "source_lang" not in st.session_state:
    st.session_state.source_lang = "English"

if "target_lang" not in st.session_state:
    st.session_state.target_lang = "Hindi"


# ---------------- CALLBACKS ----------------

def swap_languages():
    source = st.session_state.source_lang
    target = st.session_state.target_lang

    st.session_state.source_lang = target
    st.session_state.target_lang = source


def clear_all():
    st.session_state.input_text = ""
    st.session_state.translated_text = ""


def clear_history():
    st.session_state.history = []


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #101827, #172554);
    color: white;
}

h1 {
    color: #60a5fa;
}

h2, h3 {
    color: #93c5fd;
}

.stTextArea textarea {
    background-color: #f8fafc;
    color: #111827;
    border-radius: 12px;
}

.stButton button {
    border-radius: 10px;
    font-weight: bold;
    padding: 10px 20px;
}

.footer {
    text-align: center;
    color: #9ca3af;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.title("🌍 AI Language Translator")

st.write(
    "Translate text between different languages "
    "using an online translation service."
)

st.caption("Powered by Python, Streamlit and MyMemory Translation API")

st.divider()


# ---------------- LANGUAGE SELECTION ----------------

col1, col2, col3 = st.columns([4, 1, 4])

with col1:
    st.selectbox(
        "🌐 From Language",
        list(languages.keys()),
        key="source_lang"
    )

with col2:
    st.write("")
    st.write("")

    st.button(
        "🔄 Swap",
        on_click=swap_languages,
        use_container_width=True
    )

with col3:
    st.selectbox(
        "🌐 To Language",
        list(languages.keys()),
        key="target_lang"
    )


# ---------------- INPUT AND OUTPUT ----------------

input_col, output_col = st.columns(2)

with input_col:

    st.subheader("✍️ Enter Your Text")

    input_text = st.text_area(
        "Type text here",
        height=250,
        placeholder="Enter the text you want to translate...",
        key="input_text"
    )

    st.caption(f"Characters: {len(input_text)}")

    st.button(
        "🧹 Clear All",
        on_click=clear_all
    )


with output_col:

    st.subheader("✨ Translated Text")

    if st.session_state.translated_text:

        st.code(
            st.session_state.translated_text,
            language=None
        )

        st.download_button(
            label="📥 Download Translation",
            data=st.session_state.translated_text,
            file_name="translated_text.txt",
            mime="text/plain"
        )

    else:

        st.info("Your translation will appear here.")


# ---------------- TRANSLATION FUNCTION ----------------

def translate_text(text, source, target):

    source_code = languages[source]
    target_code = languages[target]

    url = "https://api.mymemory.translated.net/get"

    params = {
        "q": text,
        "langpair": f"{source_code}|{target_code}"
    }

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    translated = data.get(
        "responseData", {}
    ).get("translatedText", "")

    # Fallback if main result is empty
    if not translated.strip():

        for match in data.get("matches", []):

            candidate = match.get("translation", "")

            if candidate.strip():
                translated = candidate
                break

    translated = html.unescape(translated)

    return translated


# ---------------- TRANSLATE BUTTON ----------------

st.write("")

if st.button(
    "🚀 Translate Now",
    type="primary",
    use_container_width=True
):

    if not input_text.strip():

        st.warning("Please enter some text first!")

    elif st.session_state.source_lang == st.session_state.target_lang:

        st.warning("Please select two different languages!")

    else:

        with st.spinner("Translating your text... Please wait"):

            try:

                result = translate_text(
                    input_text,
                    st.session_state.source_lang,
                    st.session_state.target_lang
                )

                if result.strip():

                    st.session_state.translated_text = result

                    # Add translation to history
                    st.session_state.history.insert(
                        0,
                        {
                            "input": input_text,
                            "output": result,
                            "source": st.session_state.source_lang,
                            "target": st.session_state.target_lang,
                            "time": datetime.now().strftime("%H:%M:%S")
                        }
                    )

                    # Keep only latest 10 translations
                    st.session_state.history = (
                        st.session_state.history[:10]
                    )

                    st.success("Translation Successful! 🎉")

                    st.rerun()

                else:

                    st.error(
                        "Translation result was empty. "
                        "Try a shorter text or another language pair."
                    )

            except requests.exceptions.Timeout:

                st.error("The translation service took too long. Please try again.")

            except requests.exceptions.ConnectionError:

                st.error("Internet connection error. Please check your network.")

            except requests.exceptions.HTTPError:

                st.error("The translation service returned an HTTP error.")

            except Exception as e:

                st.error(f"Something went wrong: {e}")


# ---------------- TRANSLATION HISTORY ----------------

st.divider()

st.subheader("🕒 Recent Translation History")

if st.session_state.history:

    for item in st.session_state.history:

        with st.expander(
            f"{item['source']} → {item['target']} | {item['time']}"
        ):

            st.markdown("**Original Text**")
            st.write(item["input"])

            st.markdown("**Translated Text**")
            st.code(item["output"], language=None)

else:

    st.info("Your translation history will appear here.")


if st.session_state.history:

    st.button(
        "🗑️ Clear History",
        on_click=clear_history
    )


# ---------------- FOOTER ----------------

st.divider()

st.markdown("""
<div class="footer">
    🌍 AI Language Translator
    <br>
    Built with Python & Streamlit
    <br>
    CodeAlpha AI Internship Project
</div>
""", unsafe_allow_html=True)
