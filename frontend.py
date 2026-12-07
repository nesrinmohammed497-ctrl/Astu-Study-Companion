import html
import json
import uuid
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st

# ------------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------------
st.set_page_config(
    page_title="ASTU Study Companion",
    page_icon="📚",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# COMPLETE UI THEME
# ------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --bg: #120d0a;
    --bg-soft: #1a130e;
    --card: #211812;
    --card-hover: #2a1e16;
    --border: #3d2a1e;
    --border-strong: #6b4a36;
    --accent: #d6ad91;
    --accent-strong: #e8c3a5;
    --brand: #8b5e45;
    --text: #f5e9df;
    --muted: #b39e8e;
    --good: #8fc79a;
}

/* ---------- Base ---------- */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background:
        radial-gradient(900px 500px at 15% -10%, rgba(139, 94, 69, 0.28), transparent 60%),
        radial-gradient(700px 400px at 100% 0%, rgba(214, 173, 145, 0.10), transparent 60%),
        var(--bg);
    color: var(--text);
}
[data-testid="stAppViewContainer"] > .main .block-container {
    max-width: 820px;
    padding-top: 2.2rem;
    padding-bottom: 7rem;
}

/* Hide default Streamlit chrome */
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"] { display: none; }

/* ---------- Typography ---------- */
h1, h2, h3 { color: var(--accent) !important; letter-spacing: -0.01em; }
p, li, label { color: var(--text); }
a { color: var(--accent) !important; }
hr { border-color: var(--border) !important; }

/* ---------- Hero ---------- */
.hero {
    text-align: center;
    padding: 1.4rem 1rem 0.4rem 1rem;
}
.hero-badge {
    display: inline-block;
    padding: 0.28rem 0.85rem;
    border: 1px solid var(--border-strong);
    border-radius: 999px;
    background: rgba(139, 94, 69, 0.18);
    color: var(--accent);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.9rem;
    font-weight: 700;
    line-height: 1.15;
    margin: 0.9rem 0 0.4rem 0;
    background: linear-gradient(120deg, #f5e9df 10%, #d6ad91 55%, #b8764f 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-sub {
    color: var(--muted);
    font-size: 1.02rem;
    max-width: 520px;
    margin: 0 auto;
    line-height: 1.6;
}

/* ---------- Feature pills ---------- */
.pill-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.6rem;
    margin: 1.4rem 0 0.4rem 0;
}
.pill {
    padding: 0.4rem 0.9rem;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 999px;
    font-size: 0.82rem;
    color: var(--text);
}
.pill b { color: var(--accent); font-weight: 600; }

.section-label {
    text-align: center;
    color: var(--muted);
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin: 2rem 0 0.8rem 0;
}

/* ---------- Chat messages ---------- */
[data-testid="stChatMessage"] {
    background-color: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25);
    animation: fadeUp 0.35s ease both;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: linear-gradient(135deg, #34241a, #2a1d15);
    border-color: var(--border-strong);
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    line-height: 1.7;
    font-size: 0.97rem;
}
[data-testid="stChatMessage"] code {
    background: #120d0a;
    color: var(--accent-strong);
    border-radius: 6px;
    padding: 0.1rem 0.35rem;
}
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ---------- Chat input (text is always visible) ---------- */
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    background: transparent !important;
}
[data-testid="stChatInput"] {
    background-color: #211812 !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 16px !important;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.45);
    transition: border-color 0.2s, box-shadow 0.2s;
}
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] [data-baseweb="textarea"],
[data-testid="stChatInput"] [data-baseweb="base-input"],
[data-testid="stChatInput"] div {
    background-color: #211812 !important;
    border-color: transparent !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(214, 173, 145, 0.18), 0 8px 28px rgba(0, 0, 0, 0.45);
}
[data-testid="stChatInput"] textarea,
[data-testid="stChatInputTextArea"] {
    background-color: #211812 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    border: none !important;
    opacity: 1 !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: #bda795 !important;
    -webkit-text-fill-color: #bda795 !important;
    opacity: 1 !important;
}
[data-testid="stChatInput"] button {
    background: var(--brand) !important;
    border-radius: 10px !important;
}
[data-testid="stChatInput"] button:hover { background: #a46f53 !important; }
[data-testid="stChatInput"] button svg { fill: #ffffff !important; color: #ffffff !important; }

/* ---------- Buttons (FIXED: text stays visible on hover) ---------- */
.stButton button,
[data-testid="stSidebar"] .stButton button {
    width: 100%;
    background-color: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px;
    padding: 0.9rem 1rem;
    text-align: left;
    font-weight: 500;
    line-height: 1.4;
    transition: all 0.2s ease;
}
/* normal text colour, including every nested element inside the button */
.stButton button,
.stButton button *,
.stButton button p,
.stButton button span,
.stButton button div {
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
}
/* hover / focus / pressed: dark background + bright text */
.stButton button:hover,
.stButton button:focus,
.stButton button:focus-visible,
.stButton button:active,
[data-testid="stSidebar"] .stButton button:hover,
[data-testid="stSidebar"] .stButton button:focus,
[data-testid="stSidebar"] .stButton button:active {
    background-color: var(--card-hover) !important;
    border-color: var(--accent) !important;
    outline: none !important;
    box-shadow: 0 0 0 2px rgba(214, 173, 145, 0.15) !important;
}
.stButton button:hover,
.stButton button:hover *,
.stButton button:hover p,
.stButton button:hover span,
.stButton button:hover div,
.stButton button:focus,
.stButton button:focus *,
.stButton button:active,
.stButton button:active * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
/* main-area cards lift slightly on hover */
.stButton button:hover { transform: translateY(-2px); }
.stButton button:active { transform: translateY(0); }

/* Sidebar buttons are more compact and do not lift */
[data-testid="stSidebar"] .stButton button {
    padding: 0.5rem 0.75rem;
    font-size: 0.85rem;
    border-radius: 10px;
}
[data-testid="stSidebar"] .stButton button:hover { transform: none; }

/* ---------- Expanders / sources ---------- */
[data-testid="stExpander"] {
    background-color: var(--bg-soft);
    border: 1px solid var(--border);
    border-radius: 12px;
    margin-top: 0.6rem;
}
[data-testid="stExpander"] summary { color: var(--accent); font-weight: 600; }

.source-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 10px;
    padding: 0.8rem 1rem;
    margin: 0.6rem 0;
}
.source-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.5rem;
    flex-wrap: wrap;
}
.source-file {
    color: var(--accent-strong);
    font-weight: 600;
    font-size: 0.88rem;
    word-break: break-all;
}
.source-score {
    font-size: 0.74rem;
    font-weight: 600;
    color: var(--good);
    background: rgba(143, 199, 154, 0.12);
    border: 1px solid rgba(143, 199, 154, 0.35);
    padding: 0.12rem 0.55rem;
    border-radius: 999px;
    white-space: nowrap;
}
.source-text {
    color: #e3d3c5;
    font-size: 0.86rem;
    line-height: 1.6;
    max-height: 170px;
    overflow-y: auto;
    padding-right: 0.3rem;
    white-space: pre-wrap;
}
.score-bar {
    height: 4px;
    background: #120d0a;
    border-radius: 99px;
    margin-bottom: 0.6rem;
    overflow: hidden;
}
.score-fill {
    height: 100%;
    background: linear-gradient(90deg, #8b5e45, #8fc79a);
    border-radius: 99px;
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #17100c, #0f0a07);
    border-right: 1px solid var(--border);
}
.side-brand {
    font-family: 'Playfair Display', serif;
    font-size: 1.35rem;
    color: var(--accent);
    font-weight: 700;
    margin-bottom: 0.1rem;
}
.side-tag { color: var(--muted); font-size: 0.8rem; margin-bottom: 1rem; }
.side-heading {
    color: var(--muted);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin: 1.1rem 0 0.4rem 0;
}
.side-empty { color: var(--muted); font-size: 0.82rem; font-style: italic; }
.stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; margin: 0.6rem 0 0.4rem 0; }
.stat {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.7rem;
    text-align: center;
}
.stat-num { color: var(--accent-strong); font-size: 1.4rem; font-weight: 700; }
.stat-lbl { color: var(--muted); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.08em; }

/* ---------- Tooltips, spinner, alerts, scrollbar ---------- */
[data-testid="stTooltipContent"] {
    background-color: #2a1e16 !important;
    color: #f5e9df !important;
    border: 1px solid var(--border-strong);
}
[data-testid="stTooltipContent"] * { color: #f5e9df !important; }
[data-testid="stSpinner"] p { color: var(--accent) !important; }
[data-testid="stAlert"] { border-radius: 12px; }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 8px; }
::-webkit-scrollbar-track { background: transparent; }

/* ---------- Mobile ---------- */
@media (max-width: 640px) {
    .hero-title { font-size: 2.1rem; }
}
</style>
""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# CONSTANTS
# ------------------------------------------------------------------
BACKEND_URL = "http://127.0.0.1:8000/ask"
HISTORY_FILE = Path(__file__).with_name("chat_history.json")

SUGGESTIONS = [
    ("📝", "Summarize", "Summarize the main points of my study materials"),
    ("💡", "Explain", "Explain the most important concept in simple terms"),
    ("❓", "Quiz me", "Create 5 practice questions from my notes"),
    ("🔍", "Compare", "Compare the key topics covered in my materials"),
]


# ------------------------------------------------------------------
# HISTORY STORAGE (saved to chat_history.json next to this file)
# ------------------------------------------------------------------
def load_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def write_history(conversations):
    try:
        tmp = HISTORY_FILE.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(conversations, f, ensure_ascii=False, indent=2)
        tmp.replace(HISTORY_FILE)
    except OSError as error:
        st.warning(f"Could not save chat history: {error}")


def new_chat_id():
    return uuid.uuid4().hex


def save_current_conversation():
    """Save (or update) the current conversation in the history file."""
    messages = st.session_state.messages
    if not messages:
        return

    first_question = next((m["content"] for m in messages if m["role"] == "user"), "New chat")
    title = first_question.strip().replace("\n", " ")
    title = title[:40] + "…" if len(title) > 40 else title

    conversations = st.session_state.conversations
    existing = next((c for c in conversations if c["id"] == st.session_state.current_id), None)

    if existing:
        existing["messages"] = messages
        existing["title"] = title
        existing["updated"] = datetime.now().isoformat()
    else:
        conversations.append({
            "id": st.session_state.current_id,
            "title": title,
            "updated": datetime.now().isoformat(),
            "messages": messages,
        })

    conversations.sort(key=lambda c: c.get("updated", ""), reverse=True)
    write_history(conversations)


def start_new_conversation():
    save_current_conversation()
    st.session_state.current_id = new_chat_id()
    st.session_state.messages = []


def open_conversation(conv_id):
    save_current_conversation()
    conv = next((c for c in st.session_state.conversations if c["id"] == conv_id), None)
    if conv:
        st.session_state.current_id = conv["id"]
        st.session_state.messages = list(conv["messages"])


def delete_conversation(conv_id):
    st.session_state.conversations = [
        c for c in st.session_state.conversations if c["id"] != conv_id
    ]
    write_history(st.session_state.conversations)
    if conv_id == st.session_state.current_id:
        st.session_state.current_id = new_chat_id()
        st.session_state.messages = []


# ------------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------------
def render_sources(sources):
    """Render the retrieved sources as styled cards."""
    with st.expander(f"📎 View Sources ({len(sources)})"):
        for source in sources:
            file_name = html.escape(str(source.get("source", "Unknown")))
            text = html.escape(str(source.get("text", "")))
            similarity = source.get("similarity")

            score_badge = ""
            score_bar = ""
            if similarity is not None:
                score_badge = (
                    f'<span class="source-score">Similarity: {html.escape(str(similarity))}</span>'
                )
                try:
                    pct = max(0.0, min(1.0, float(similarity))) * 100
                    score_bar = (
                        f'<div class="score-bar"><div class="score-fill" '
                        f'style="width:{pct:.0f}%"></div></div>'
                    )
                except (TypeError, ValueError):
                    pass

            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-head">
                        <span class="source-file">📄 {file_name}</span>
                        {score_badge}
                    </div>
                    {score_bar}
                    <div class="source-text">{text}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ------------------------------------------------------------------
# SESSION STATE
# ------------------------------------------------------------------
if "conversations" not in st.session_state:
    st.session_state.conversations = load_history()
if "current_id" not in st.session_state:
    st.session_state.current_id = new_chat_id()
if "messages" not in st.session_state:
    st.session_state.messages = []

# ------------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="side-brand">📚 ASTU Companion</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="side-tag">Your AI-powered study partner</div>',
        unsafe_allow_html=True,
    )

    if st.button("✨ New conversation", key="new_chat"):
        start_new_conversation()
        st.rerun()

    # --- Quick questions (always available, work any number of times) ---
    st.markdown('<div class="side-heading">⚡ Quick questions</div>', unsafe_allow_html=True)
    for i, (icon, title, prompt) in enumerate(SUGGESTIONS):
        if st.button(f"{icon}  {title}", key=f"side_suggest_{i}", help=prompt):
            st.session_state.pending_question = prompt
            st.rerun()

    # --- Saved conversations ---
    st.markdown('<div class="side-heading">🕘 Previous conversations</div>', unsafe_allow_html=True)
    if not st.session_state.conversations:
        st.markdown('<div class="side-empty">No saved conversations yet.</div>', unsafe_allow_html=True)
    else:
        for conv in st.session_state.conversations:
            is_active = conv["id"] == st.session_state.current_id
            label = ("▸ " if is_active else "💬 ") + conv.get("title", "Conversation")
            col_open, col_del = st.columns([5, 1])
            with col_open:
                if st.button(label, key=f"open_{conv['id']}"):
                    open_conversation(conv["id"])
                    st.rerun()
            with col_del:
                if st.button("🗑", key=f"del_{conv['id']}", help="Delete this conversation"):
                    delete_conversation(conv["id"])
                    st.rerun()

    # --- Stats ---
    user_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
    source_count = sum(
        len(m.get("sources", [])) for m in st.session_state.messages if m["role"] == "assistant"
    )
    st.markdown('<div class="side-heading">📊 This conversation</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="stat-grid">
            <div class="stat"><div class="stat-num">{user_count}</div><div class="stat-lbl">Questions</div></div>
            <div class="stat"><div class="stat-num">{source_count}</div><div class="stat-lbl">Sources used</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------
# QUESTION INPUT (read first so the screen below is always up to date)
# ------------------------------------------------------------------
typed_question = st.chat_input("Ask anything about your study materials...")
pending_question = st.session_state.pop("pending_question", None)
question = typed_question or pending_question

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

# ------------------------------------------------------------------
# WELCOME SCREEN (only when chat is empty)
# ------------------------------------------------------------------
if not st.session_state.messages:
    st.markdown(
        """
        <div class="hero">
            <span class="hero-badge">ASTU · Study Assistant</span>
            <div class="hero-title">Study smarter,<br>not harder.</div>
            <div class="hero-sub">
                Ask questions about your course materials and get clear answers
                with the exact sources they came from.
            </div>
        </div>
        <div class="pill-row">
            <span class="pill">⚡ <b>Instant</b> answers</span>
            <span class="pill">📎 <b>Cited</b> sources</span>
            <span class="pill">🎓 <b>Built</b> for students</span>
        </div>
        <div class="section-label">Try asking</div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(2)
    for i, (icon, title, prompt) in enumerate(SUGGESTIONS):
        with cols[i % 2]:
            if st.button(f"{icon}  {title}\n\n{prompt}", key=f"suggest_{i}"):
                st.session_state.pending_question = prompt
                st.rerun()
else:
    st.markdown(
        '<div style="display:flex;align-items:center;gap:0.6rem;margin-bottom:0.4rem;">'
        '<span style="font-size:1.6rem;">📚</span>'
        '<span style="font-family:Playfair Display,serif;font-size:1.5rem;'
        'font-weight:700;color:#d6ad91;">ASTU Study Companion</span></div>',
        unsafe_allow_html=True,
    )
    st.divider()

# DOCUMENT UPLOAD SECTION
st.sidebar.title("📂 Study Materials")

st.sidebar.write("Upload your lecture notes here.")

uploaded_file = st.sidebar.file_uploader(
    "Choose a document",
    type=["pdf", "txt"]
)

if st.sidebar.button("Upload Document", use_container_width=True):

    if uploaded_file is None:
        st.sidebar.warning("Please select a document first.")

    else:
        with st.sidebar.spinner("Uploading and processing..."):

            try:
                response = requests.post(
                    "http://127.0.0.1:8000/upload",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type
                        )
                    },
                    timeout=300
                )

                response.raise_for_status()

                result = response.json()

                st.sidebar.success(result["message"])

                st.sidebar.write(
                    f"File: {result['filename']}"
                )

                st.sidebar.write(
                    f"Documents processed: {result['documents_processed']}"
                )

            except requests.exceptions.RequestException as error:
                st.sidebar.error(f"Upload failed: {error}")


# ------------------------------------------------------------------
# DISPLAY MESSAGES
# ------------------------------------------------------------------
for message in st.session_state.messages:
    avatar = "🧑‍🎓" if message["role"] == "user" else "🎓"

    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

        if message.get("sources"):
            render_sources(message["sources"])

# ------------------------------------------------------------------
# PROCESS QUESTION
# ------------------------------------------------------------------
if question:

    with st.chat_message("assistant", avatar="🎓"):

        with st.spinner("Searching your study materials..."):

            try:

                response = requests.post(
                    BACKEND_URL,
                    json={"question": question},
                    timeout=300
                )

                response.raise_for_status()

                result = response.json()

                answer = result["answer"]
                sources = result["sources"]

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

                save_current_conversation()
                st.rerun()

            except requests.exceptions.RequestException as error:

                save_current_conversation()
                st.error(
                    f"⚠️ Backend connection failed. Make sure the server is running "
                    f"on {BACKEND_URL.rsplit('/', 1)[0]}.\n\nDetails: {error}"
                )