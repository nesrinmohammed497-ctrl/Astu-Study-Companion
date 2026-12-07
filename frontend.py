
import streamlit as st
import requests

# Page configuration
st.set_page_config(
    page_title="ASTU Study Companion",
    page_icon="📚",
    layout="centered"
)

# Custom styling
st.markdown("""
<style>
    .stApp {
        background-color: #120d0a;
        color: #ffffff;
    }

    h1 {
        color: #c89b7b;
    }

    .subtitle {
        color: #b8a99e;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("📚 ASTU Study Companion")

st.markdown(
    '<p class="subtitle">Your AI-powered academic study assistant</p>',
    unsafe_allow_html=True
)

st.divider()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if "sources" in message:
            with st.expander("View Sources"):
                for source in message["sources"]:
                    st.write(source["source"])
                    st.write(source["text"])

# Chat input
question = st.chat_input("Ask anything about your study materials...")

if question:

    # Display student question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Send question to FastAPI
    with st.chat_message("assistant"):

        with st.spinner("Searching your study materials..."):

            try:
                response = requests.post(
                    "http://127.0.0.1:8000/ask",
                    json={"question": question},
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

                answer = result["answer"]
                sources = result["sources"]

                st.markdown(answer)

                with st.expander("View Sources"):
                    for source in sources:
                        st.markdown(
                            f"**File:** {source['source']}"
                        )
                        st.write(source["text"])
                        st.caption(
                            f"Similarity: {source['similarity']}"
                        )
                        st.divider()

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except requests.exceptions.RequestException as error:
                st.error(f"Backend connection failed: {error}")
