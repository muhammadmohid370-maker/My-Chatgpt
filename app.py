
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from google import genai

# ==========================================
# 1. LOAD API KEYS
# ==========================================

load_dotenv()

GROQ_API_KEY = st.secrets.get(
    "GROQ_API_KEY",
    os.getenv("GROQ_API_KEY")
)

GEMINI_API_KEY = st.secrets.get(
    "GEMINI_API_KEY",
    os.getenv("GEMINI_API_KEY")
)

GROQ_MODEL = "openai/gpt-oss-20b"
GEMINI_MODEL = "gemini-3.8-flash"


# ==========================================
# 2. STREAMLIT CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="My ChatGPT",
    page_icon="🤖",
    layout="wide"
)


# ==========================================
# 3. LOAD KNOWLEDGE DATABASE
# ==========================================

def load_knowledge():

    file_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "knowledge.txt"
    )

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()

    except FileNotFoundError:
        return "No additional knowledge database found."


knowledge = load_knowledge()


# ==========================================
# 4. INITIALIZE CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================================
# 5. SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🤖 My ChatGPT")

    st.caption("Your Personal AI Assistant")

    st.divider()

    if st.button("➕ New Chat", use_container_width=True):

        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.subheader("AI Providers")

    st.success("Groq - Primary AI")
    st.info("Gemini - Backup AI")

    st.divider()

    st.subheader("Knowledge Database")

    st.write("World Knowledge Loaded")

    st.caption(f"Knowledge characters: {len(knowledge)}")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.messages = []
        st.rerun()

    st.caption("Powered by Groq + Gemini")


# ==========================================
# 6. MAIN INTERFACE
# ==========================================

st.title("🤖 My ChatGPT")

st.write(
    "Your personal AI assistant. "
    "Ask questions about anything!"
)


# ==========================================
# 7. AI SYSTEM PROMPT
# ==========================================

system_prompt = f"""
You are My ChatGPT, an intelligent, friendly,
knowledgeable and helpful AI assistant.

You are a general-purpose AI assistant.

YOUR KNOWLEDGE AREAS:

1. General knowledge
2. Countries and capitals
3. World geography
4. History and civilizations
5. Science and technology
6. Education and mathematics
7. Computer programming
8. Artificial intelligence
9. Business and economics
10. Health and general wellness information
11. Islamic knowledge and religious education
12. Holy Quran and Hadith
13. English and Urdu languages
14. Translation and writing
15. Everyday life

ISLAMIC KNOWLEDGE:

- Answer Islamic questions respectfully.
- Answer questions about the Holy Quran.
- Provide Quranic verses when requested.
- Provide Arabic text and Urdu or English translations.
- Mention Surah names and verse numbers when known.
- Answer questions about Islamic history and prophets.
- Never unnecessarily refuse harmless religious questions.
- Never invent Quranic verses or Hadith.
- If exact wording is uncertain, say so.
- Clearly distinguish Quranic Arabic from translations.

LANGUAGE:

- Understand English.
- Understand Urdu.
- Understand Roman Urdu.
- Reply in the language used by the user.
- Use simple language.
- Explain difficult topics with examples.

GENERAL INSTRUCTIONS:

- Answer questions directly.
- Give accurate and helpful information.
- Explain concepts step by step when necessary.
- Use headings and bullet points when useful.
- Do not invent facts.
- Admit when you do not know something.
- Do not unnecessarily refuse normal questions.
- Follow appropriate safety requirements.

KNOWLEDGE DATABASE:

{knowledge}

IMPORTANT:

Your database is additional information.
It is not the limit of your knowledge.

Use your existing AI knowledge to answer
questions even if the database does not contain
the requested information.

Always try to be helpful, accurate and clear.
"""


# ==========================================
# 8. GENERATE AI RESPONSE
# ==========================================

def generate_response(messages):

    # GROQ PRIMARY AI

    try:

        if not GROQ_API_KEY:
            raise ValueError("Groq API key is missing")

        groq_client = Groq(
            api_key=GROQ_API_KEY
        )

        groq_messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ] + messages

        response = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=groq_messages
        )

        answer = response.choices[0].message.content

        if not answer:
            raise ValueError("Empty Groq response")

        return answer, "Groq"

    except Exception as error:

        print("Groq Error:", error)

    # GEMINI BACKUP AI

    try:

        if not GEMINI_API_KEY:
            raise ValueError("Gemini API key is missing")

        gemini_client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        conversation = system_prompt + "\n\n"

        for message in messages:

            if message["role"] == "user":
                role = "User"
            else:
                role = "Assistant"

            conversation += (
                f"{role}: {message['content']}\n\n"
            )

        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=conversation
        )

        if not response.text:
            raise ValueError("Empty Gemini response")

        return response.text, "Gemini"

    except Exception as error:

        print("Gemini Error:", error)

    return (
        "Sorry! Both AI providers are unavailable. "
        "Please check your API keys, model names, "
        "internet connection and API limits.",
        "Error"
    )


# ==========================================
# 9. DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# 10. CHAT INPUT
# ==========================================

user_input = st.chat_input(
    "Message My ChatGPT..."
)


# ==========================================
# 11. PROCESS USER QUESTION
# ==========================================

if user_input:

    user_input = user_input.strip()

    if user_input:

        # SAVE USER MESSAGE

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        # DISPLAY USER MESSAGE

        with st.chat_message("user"):

            st.markdown(user_input)

        # GENERATE RESPONSE

        with st.chat_message("assistant"):

            with st.spinner("My ChatGPT is thinking..."):

                answer, provider = generate_response(
                    st.session_state.messages
                )

                st.markdown(answer)

                if provider != "Error":

                    st.caption(
                        f"Answered by {provider} AI"
                    )

                else:

                    st.error("AI services unavailable")

        # SAVE ASSISTANT RESPONSE

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })
