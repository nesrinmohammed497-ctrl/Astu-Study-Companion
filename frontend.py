import html
import json
import uuid
import os
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st

# ------------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------------
st.set_page_config(
    page_title="ASTU Study Companion",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# COMPLETE UI THEME
# ------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@600;700;800&display=swap');

:root {
    --bg: #0a0f1e;
    --bg-soft: #0e1527;
    --surface: #131c33;
    --surface-2: #1a2542;
    --border: #243153;
    --border-strong: #34457a;
    --primary: #6366f1;
    --primary-soft: #818cf8;
    --cyan: #22d3ee;
    --text: #e8ecf8;
    --muted: #8d98b8;
    --success: #34d399;
    --warning: #fbbf24;
    --grad: linear-gradient(135deg, #6366f1 0%, #22b8e8 100%);
}

/* ---------- Base ---------- */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background:
        radial-gradient(1000px 520px at 8% -10%, rgba(99, 102, 241, 0.24), transparent 60%),
        radial-gradient(800px 460px at 100% 0%, rgba(34, 211, 238, 0.13), transparent 60%),
        linear-gradient(rgba(255, 255, 255, 0.022) 1px, transparent 1px) 0 0 / 44px 44px,
        linear-gradient(90deg, rgba(255, 255, 255, 0.022) 1px, transparent 1px) 0 0 / 44px 44px,
        var(--bg);
    color: var(--text);
}
[data-testid="stAppViewContainer"] > .main .block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 840px;
    padding-top: 2rem;
    padding-bottom: 7rem;
}

/* Hide default Streamlit chrome */
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"] { display: none; }

/* ---------- Typography ---------- */
h1, h2, h3 { color: var(--text) !important; letter-spacing: -0.01em; }
.stMarkdown p, .stMarkdown li, label, label p { color: var(--text); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--muted) !important; }
a { color: var(--primary-soft) !important; }
hr { border-color: var(--border) !important; }

/* ---------- Hero ---------- */
.hero { text-align: center; padding: 1.6rem 1rem 0.2rem 1rem; }
.hero-badge {
    display: inline-flex; align-items: center; gap: 0.45rem;
    padding: 0.32rem 0.95rem;
    border: 1px solid var(--border-strong);
    border-radius: 999px;
    background: rgba(99, 102, 241, 0.14);
    color: var(--primary-soft);
    font-size: 0.72rem; font-weight: 600;
    letter-spacing: 0.12em; text-transform: uppercase;
}
.hero-title {
    font-family: 'Sora', sans-serif;
    font-size: 2.8rem; font-weight: 800; line-height: 1.15;
    margin: 1rem 0 0.6rem 0;
    background: linear-gradient(120deg, #ffffff 15%, #a5b4fc 55%, #22d3ee 100%);
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-sub {
    color: var(--muted); font-size: 1.02rem; line-height: 1.65;
    max-width: 540px; margin: 0 auto;
}

/* ---------- Steps / features ---------- */
.steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.8rem; margin: 1.6rem 0 0.4rem 0; }
.step {
    background: rgba(19, 28, 51, 0.75);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 0.9rem 1rem;
    backdrop-filter: blur(6px);
}
.step-num {
    display: inline-flex; align-items: center; justify-content: center;
    width: 26px; height: 26px; border-radius: 8px;
    background: var(--grad); color: #fff; font-size: 0.8rem; font-weight: 700;
    margin-bottom: 0.5rem;
}
.step-title { color: var(--text); font-weight: 600; font-size: 0.92rem; }
.step-text { color: var(--muted); font-size: 0.8rem; line-height: 1.5; margin-top: 0.15rem; }

.section-label {
    text-align: center; color: var(--muted);
    font-size: 0.74rem; font-weight: 600;
    letter-spacing: 0.16em; text-transform: uppercase;
    margin: 2rem 0 0.9rem 0;
}

/* ---------- Auth ---------- */
[data-testid="stForm"] {
    background: rgba(19, 28, 51, 0.85);
    border: 1px solid var(--border) !important;
    border-radius: 18px;
    padding: 1.4rem 1.4rem 1.1rem 1.4rem;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
}
button[data-baseweb="tab"] { color: var(--muted) !important; font-weight: 600; background: transparent !important; }
button[data-baseweb="tab"][aria-selected="true"] { color: #ffffff !important; }
[data-baseweb="tab-highlight"] { background: var(--grad) !important; height: 3px !important; border-radius: 3px; }
[data-baseweb="tab-border"] { background-color: var(--border) !important; }

/* ---------- Inputs ---------- */
[data-testid="stTextInputRootElement"],
[data-testid="stTextInputRootElement"] > div,
[data-baseweb="input"],
[data-baseweb="base-input"] {
    background-color: #0e1527 !important;
    border-color: #243153 !important;
    border-radius: 12px !important;
}
.stTextInput input,
[data-baseweb="input"] input,
[data-baseweb="base-input"] input {
    background-color: #0e1527 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    opacity: 1 !important;
}
.stTextInput input::placeholder {
    color: #8d98b8 !important;
    -webkit-text-fill-color: #8d98b8 !important;
    opacity: 1 !important;
}
/* browser autofill / saved passwords */
.stTextInput input:-webkit-autofill,
.stTextInput input:-webkit-autofill:hover,
.stTextInput input:-webkit-autofill:focus {
    -webkit-box-shadow: 0 0 0 1000px #0e1527 inset !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
}
[data-baseweb="input"]:focus-within {
    border-color: #818cf8 !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.25);
}
.stTextInput button { background: transparent !important; }
.stTextInput button svg { fill: #8d98b8 !important; color: #8d98b8 !important; }

/* ---------- Chat header ---------- */
.chat-header {
    display: flex; justify-content: space-between; align-items: center; gap: 1rem;
    padding: 0.9rem 1.1rem; margin-bottom: 1rem;
    background: rgba(19, 28, 51, 0.8);
    border: 1px solid var(--border); border-radius: 16px;
    backdrop-filter: blur(6px);
}
.chat-title { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.05rem; color: var(--text); }
.chat-sub { color: var(--muted); font-size: 0.78rem; margin-top: 0.1rem; }
.badge-live {
    white-space: nowrap; font-size: 0.72rem; font-weight: 600;
    color: var(--success);
    background: rgba(52, 211, 153, 0.10);
    border: 1px solid rgba(52, 211, 153, 0.35);
    padding: 0.25rem 0.7rem; border-radius: 999px;
}

/* ---------- Chat messages ---------- */
[data-testid="stChatMessage"] {
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.25);
    animation: fadeUp 0.35s ease both;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.22), rgba(34, 211, 238, 0.10));
    border-color: var(--border-strong);
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li { line-height: 1.7; font-size: 0.97rem; color: var(--text); }
[data-testid="stChatMessage"] code {
    background: #070b16; color: #a5f3fc;
    border-radius: 6px; padding: 0.1rem 0.35rem;
}
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ---------- Chat input (text always visible) ---------- */
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] { background: transparent !important; }
[data-testid="stChatInput"] {
    background-color: var(--surface) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 18px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
    transition: border-color 0.2s, box-shadow 0.2s;
}
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] [data-baseweb="textarea"],
[data-testid="stChatInput"] [data-baseweb="base-input"],
[data-testid="stChatInput"] div {
    background-color: var(--surface) !important;
    border-color: transparent !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: var(--primary-soft) !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.25), 0 10px 30px rgba(0, 0, 0, 0.45);
}
[data-testid="stChatInput"] textarea,
[data-testid="stChatInputTextArea"] {
    background-color: var(--surface) !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    border: none !important;
    opacity: 1 !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: var(--muted) !important;
    -webkit-text-fill-color: var(--muted) !important;
    opacity: 1 !important;
}
[data-testid="stChatInput"] button { background: var(--grad) !important; border-radius: 12px !important; }
[data-testid="stChatInput"] button:hover { filter: brightness(1.12); }
[data-testid="stChatInput"] button svg { fill: #ffffff !important; color: #ffffff !important; }

/* ---------- Buttons (text always visible, also on hover) ---------- */
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button {
    width: 100%;
    background-color: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px;
    padding: 1rem 1.1rem;
    min-height: 92px;
    text-align: left;
    justify-content: flex-start;
    font-weight: 500;
    line-height: 1.45;
    transition: all 0.2s ease;
}
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button,
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button * {
    color: var(--text) !important;
    -webkit-text-fill-color: var(--text) !important;
    text-align: left;
}
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button:is(:hover, :focus, :focus-visible, :active) {
    background-color: var(--surface-2) !important;
    border-color: var(--primary-soft) !important;
    outline: none !important;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2) !important;
}
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button:is(:hover, :focus, :active),
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button:is(:hover, :focus, :active) * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
.stButton button:hover { transform: translateY(-2px); }
.stButton button:active { transform: translateY(0); }

/* Primary buttons: gradient */
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button:is([kind="primary"], [kind="primaryFormSubmit"], [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]),
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button:is([kind="primary"], [kind="primaryFormSubmit"], [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]):is(:hover, :focus, :active) {
    background: var(--grad) !important;
    border: none !important;
    min-height: 0;
    padding: 0.7rem 1rem;
    justify-content: center;
    text-align: center;
    font-weight: 600;
    box-shadow: 0 8px 20px rgba(99, 102, 241, 0.35) !important;
}
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button:is([kind="primary"], [kind="primaryFormSubmit"], [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]) * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    text-align: center;
}
:is(.stButton, .stDownloadButton, [data-testid="stFormSubmitButton"]) button:is([kind="primary"], [kind="primaryFormSubmit"], [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]):hover {
    filter: brightness(1.1);
}

/* Sidebar buttons are compact */
[data-testid="stSidebar"] :is(.stButton, .stDownloadButton) button {
    min-height: 0;
    padding: 0.5rem 0.75rem;
    font-size: 0.85rem;
    border-radius: 10px;
}
[data-testid="stSidebar"] .stButton button:hover { transform: none; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c1326, #080c18);
    border-right: 1px solid var(--border);
}
.side-brand { display: flex; align-items: center; gap: 0.7rem; margin-bottom: 0.9rem; }
.side-logo {
    width: 40px; height: 40px; border-radius: 12px;
    background: var(--grad);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.3rem;
    box-shadow: 0 8px 18px rgba(99, 102, 241, 0.4);
}
.side-name { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 1.05rem; color: var(--text); line-height: 1.1; }
.side-tag { color: var(--muted); font-size: 0.74rem; margin-top: 0.15rem; }
.user-chip {
    display: flex; align-items: center; gap: 0.65rem;
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 12px; padding: 0.55rem 0.7rem; margin-bottom: 0.8rem;
}
.user-avatar {
    width: 32px; height: 32px; border-radius: 50%;
    background: var(--grad); color: #fff; font-weight: 700; font-size: 0.85rem;
    display: flex; align-items: center; justify-content: center;
}
.user-name { color: var(--text); font-size: 0.85rem; font-weight: 600; line-height: 1.1; }
.user-role { color: var(--success); font-size: 0.7rem; margin-top: 0.1rem; }
.side-heading {
    color: var(--muted); font-size: 0.7rem; font-weight: 600;
    letter-spacing: 0.14em; text-transform: uppercase;
    margin: 1.3rem 0 0.5rem 0;
}
.side-empty { color: var(--muted); font-size: 0.82rem; font-style: italic; }
.doc-chip {
    display: flex; align-items: center; gap: 0.5rem;
    background: rgba(52, 211, 153, 0.07);
    border: 1px solid rgba(52, 211, 153, 0.25);
    color: var(--text); font-size: 0.78rem;
    padding: 0.4rem 0.65rem; border-radius: 10px; margin-top: 0.4rem;
    word-break: break-all;
}
.stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; margin: 0.4rem 0 0.7rem 0; }
.stat {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 12px; padding: 0.7rem; text-align: center;
}
.stat-num { color: #ffffff; font-size: 1.4rem; font-weight: 700; font-family: 'Sora', sans-serif; }
.stat-lbl { color: var(--muted); font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.08em; }

/* ---------- File uploader ---------- */
[data-testid="stFileUploaderDropzone"] {
    background: var(--surface) !important;
    border: 1.5px dashed var(--border-strong) !important;
    border-radius: 14px !important;
}
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--primary-soft) !important; }
[data-testid="stFileUploaderDropzone"] *,
[data-testid="stFileUploaderFile"] * { color: var(--muted) !important; }
[data-testid="stFileUploaderDropzone"] button {
    background: var(--surface-2) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 10px !important;
}
[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploaderDropzone"] button * { color: var(--text) !important; }

/* ---------- Expanders / sources ---------- */
[data-testid="stExpander"] {
    background-color: var(--bg-soft);
    border: 1px solid var(--border);
    border-radius: 14px;
    margin-top: 0.6rem;
}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--primary-soft) !important; font-weight: 600; }

.source-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--primary-soft);
    border-radius: 12px;
    padding: 0.8rem 1rem;
    margin: 0.6rem 0;
}
.source-head { display: flex; justify-content: space-between; align-items: center; gap: 0.6rem; margin-bottom: 0.5rem; flex-wrap: wrap; }
.source-file { color: #c7d2fe; font-weight: 600; font-size: 0.88rem; word-break: break-all; }
.source-score {
    font-size: 0.72rem; font-weight: 600; white-space: nowrap;
    padding: 0.12rem 0.6rem; border-radius: 999px;
}
.source-score.high { color: var(--success); background: rgba(52, 211, 153, 0.12); border: 1px solid rgba(52, 211, 153, 0.35); }
.source-score.mid  { color: var(--warning); background: rgba(251, 191, 36, 0.10); border: 1px solid rgba(251, 191, 36, 0.35); }
.source-score.low  { color: var(--muted);   background: rgba(141, 152, 184, 0.10); border: 1px solid rgba(141, 152, 184, 0.35); }
.source-text {
    color: #cbd5ee; font-size: 0.86rem; line-height: 1.6;
    max-height: 170px; overflow-y: auto; padding-right: 0.3rem; white-space: pre-wrap;
}
.score-bar { height: 4px; background: #070b16; border-radius: 99px; margin-bottom: 0.6rem; overflow: hidden; }
.score-fill { height: 100%; background: var(--grad); border-radius: 99px; }

/* ---------- Custom notices (success / error on the login page) ---------- */
.notice {
    display: flex; align-items: flex-start; gap: 0.6rem;
    padding: 0.85rem 1rem; margin: 0.8rem 0;
    border-radius: 12px; font-size: 0.92rem; line-height: 1.5;
    color: #ffffff !important;
}
.notice.success { background: #0f3d2e; border: 1px solid #34d399; }
.notice.error   { background: #4a1c24; border: 1px solid #f87171; }

/* ---------- Tooltips, spinner, scrollbar ---------- */
[data-testid="stTooltipContent"] {
    background-color: var(--surface-2) !important;
    color: var(--text) !important;
    border: 1px solid var(--border-strong);
}
[data-testid="stTooltipContent"] * { color: var(--text) !important; }
[data-testid="stSpinner"] p { color: var(--primary-soft) !important; }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 8px; }
::-webkit-scrollbar-track { background: transparent; }

/* ---------- Alerts (built-in Streamlit messages, e.g. in the sidebar) ---------- */
[data-testid="stAlert"],
[data-testid="stNotification"],
div[role="alert"] {
    border-radius: 12px !important;
    background-color: #1a2542 !important;
    border: 1px solid #34457a !important;
}
[data-testid="stAlert"] *,
[data-testid="stAlertContainer"] *,
[data-testid="stNotification"] *,
[data-testid="stNotificationContent"] *,
div[role="alert"] * {
    color: #e8ecf8 !important;
    -webkit-text-fill-color: #e8ecf8 !important;
    opacity: 1 !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]),
div[role="alert"]:has([data-testid="stAlertContentSuccess"]) {
    background-color: rgba(52, 211, 153, 0.14) !important;
    border-color: rgba(52, 211, 153, 0.55) !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]),
div[role="alert"]:has([data-testid="stAlertContentError"]) {
    background-color: rgba(248, 113, 113, 0.14) !important;
    border-color: rgba(248, 113, 113, 0.55) !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]),
div[role="alert"]:has([data-testid="stAlertContentWarning"]) {
    background-color: rgba(251, 191, 36, 0.12) !important;
    border-color: rgba(251, 191, 36, 0.5) !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]),
div[role="alert"]:has([data-testid="stAlertContentInfo"]) {
    background-color: rgba(99, 102, 241, 0.16) !important;
    border-color: rgba(129, 140, 248, 0.55) !important;
}

/* ---------- Mobile ---------- */
@media (max-width: 640px) {
    .hero-title { font-size: 2rem; }
    .steps { grid-template-columns: 1fr; }
    .chat-header { flex-direction: column; align-items: flex-start; }
}
</style>
""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# CONSTANTS
# ------------------------------------------------------------------
API_BASE_URL = st.secrets.get(
    "API_BASE_URL",
    os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
).rstrip("/")
BACKEND_URL = f"{API_BASE_URL}/ask"

# (icon, title, short description, full question sent to the backend)
SUGGESTIONS = [
    ("📝", "Summarize", "Get the key points of your notes", "Summarize the main points of my study materials"),
    ("💡", "Explain", "Understand the core idea simply", "Explain the most important concept in simple terms"),
    ("❓", "Quiz me", "Practice with 5 questions", "Create 5 practice questions from my notes"),
    ("🔍", "Compare", "See how topics relate", "Compare the key topics covered in my materials"),
]


def get_history_file():
    user_id = st.session_state.get("user_id")
    return Path(__file__).with_name(f"chat_history_{user_id}.json")


# ------------------------------------------------------------------
# SMALL UI HELPERS
# ------------------------------------------------------------------
def ui(markup):
    """Render HTML safely: strips indentation and blank lines so Markdown never breaks it."""
    cleaned = "".join(line.strip() for line in markup.strip().splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def greeting():
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    if hour < 18:
        return "Good afternoon"
    return "Good evening"


def notice(kind, text):
    """Show a success / error message that is always readable."""
    icon = "✅" if kind == "success" else "⚠️"
    st.markdown(
        f'<div class="notice {kind}"><span>{icon}</span><span>{html.escape(str(text))}</span></div>',
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------
# HISTORY STORAGE (one file per student, next to this script)
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# HISTORY STORAGE (Supabase through FastAPI)
# ------------------------------------------------------------------
def auth_headers():
    return {
        "Authorization": f"Bearer {st.session_state.token}"
    }


def load_history():
    try:
        response = requests.get(
            f"{API_BASE_URL}/conversations",
            headers=auth_headers(),
            timeout=30,
        )
        response.raise_for_status()

        conversations = response.json()

        for conversation in conversations:
            conversation["updated"] = conversation.get(
                "updated_at", conversation.get("created_at", "")
            )

        return conversations

    except requests.exceptions.RequestException as error:
        st.error(f"Could not load saved conversations: {error}")
        return []


def new_chat_id():
    return str(uuid.uuid4())


def conversation_title(messages):
    first_question = next(
        (m["content"] for m in messages if m["role"] == "user"),
        "New chat"
    )
    title = first_question.strip().replace("\n", " ")
    return title[:40] + "…" if len(title) > 40 else title


def save_current_conversation():
    """Save the current conversation to Supabase through the backend."""
    messages = st.session_state.messages

    if not messages:
        return

    conversation = {
        "id": st.session_state.current_id,
        "title": conversation_title(messages),
        "messages": messages,
    }

    try:
        response = requests.post(
            f"{API_BASE_URL}/conversations",
            json=conversation,
            headers=auth_headers(),
            timeout=30,
        )
        response.raise_for_status()

        saved = response.json().get("data", [])

        updated_at = (
            saved[0].get("updated_at", datetime.now().isoformat())
            if saved else datetime.now().isoformat()
        )

        existing = next(
            (
                c for c in st.session_state.conversations
                if c["id"] == conversation["id"]
            ),
            None,
        )

        local_conversation = {
            **conversation,
            "updated": updated_at,
        }

        if existing:
            existing.update(local_conversation)
        else:
            st.session_state.conversations.append(local_conversation)

        st.session_state.conversations.sort(
            key=lambda c: c.get("updated", ""),
            reverse=True,
        )

    except requests.exceptions.RequestException as error:
        st.error(f"Could not save conversation: {error}")


def start_new_conversation():
    save_current_conversation()
    st.session_state.current_id = new_chat_id()
    st.session_state.messages = []


def open_conversation(conv_id):
    save_current_conversation()

    conv = next(
        (c for c in st.session_state.conversations if c["id"] == conv_id),
        None,
    )

    if conv:
        st.session_state.current_id = conv["id"]
        st.session_state.messages = list(conv.get("messages", []))


def delete_conversation(conv_id):
    try:
        response = requests.delete(
            f"{API_BASE_URL}/conversations/{conv_id}",
            headers=auth_headers(),
            timeout=30,
        )
        response.raise_for_status()

        st.session_state.conversations = [
            c for c in st.session_state.conversations
            if c["id"] != conv_id
        ]

        if conv_id == st.session_state.current_id:
            st.session_state.current_id = new_chat_id()
            st.session_state.messages = []

    except requests.exceptions.RequestException as error:
        st.error(f"Could not delete conversation: {error}")


def conversation_as_text():
    """Plain-text export of the current conversation."""
    lines = []
    for m in st.session_state.messages:
        who = "You" if m["role"] == "user" else "ASTU Study Companion"
        lines.append(f"{who}:\n{m['content']}\n")
        if m.get("sources"):
            names = sorted({str(s.get("source", "Unknown")) for s in m["sources"]})
            lines.append("Sources: " + ", ".join(names) + "\n")
    return "\n".join(lines)


# ------------------------------------------------------------------
# SOURCES RENDERING
# ------------------------------------------------------------------
def render_sources(sources):
    """Render the retrieved sources as styled cards."""
    with st.expander(f"📎 Sources ({len(sources)})"):
        cards = []
        for source in sources:
            file_name = html.escape(str(source.get("source", "Unknown")))
            text = html.escape(str(source.get("text", "")))
            similarity = source.get("similarity")

            badge = ""
            bar = ""
            if similarity is not None:
                tone = "mid"
                label = str(similarity)
                try:
                    value = float(similarity)
                    pct = max(0.0, min(1.0, value)) * 100
                    tone = "high" if value >= 0.75 else "mid" if value >= 0.5 else "low"
                    label = f"{value:.2f}"
                    bar = (
                        '<div class="score-bar"><div class="score-fill" '
                        f'style="width:{pct:.0f}%"></div></div>'
                    )
                except (TypeError, ValueError):
                    pass
                badge = f'<span class="source-score {tone}">Similarity {html.escape(label)}</span>'

            cards.append(
                '<div class="source-card">'
                '<div class="source-head">'
                f'<span class="source-file">📄 {file_name}</span>{badge}'
                "</div>"
                f"{bar}"
                f'<div class="source-text">{text}</div>'
                "</div>"
            )
        st.markdown("".join(cards), unsafe_allow_html=True)


# ------------------------------------------------------------------
# AUTHENTICATION
# ------------------------------------------------------------------
if "token" not in st.session_state:
    st.session_state.token = None

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if not st.session_state.token:
    ui(
        """
        <div class="hero">
            <span class="hero-badge">🎓 ASTU · Study Assistant</span>
            <div class="hero-title">Welcome back.</div>
            <div class="hero-sub">
                Log in or create an account to chat with your own private study materials.
            </div>
        </div>
        """
    )

    st.write("")
    login_tab, register_tab = st.tabs(["Log in", "Create account"])

    with login_tab:
        with st.form("login_form"):
            login_username = st.text_input("Username", key="login_username", placeholder="Your username")
            login_password = st.text_input(
                "Password", type="password", key="login_password", placeholder="Your password"
            )
            login_submitted = st.form_submit_button(
                "Log in", use_container_width=True, type="primary"
            )

        if login_submitted:
            try:
                response = requests.post(
                    f"{API_BASE_URL}/login",
                    json={
                        "username": login_username,
                        "password": login_password,
                    },
                    timeout=30,
                )
                response.raise_for_status()
                token = response.json()["access_token"]

                me_response = requests.get(
                    f"{API_BASE_URL}/me",
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=30,
                )
                me_response.raise_for_status()

                st.session_state.token = token
                st.session_state.user_id = me_response.json()["user_id"]
                st.session_state.conversations = load_history()
                st.session_state.current_id = new_chat_id()
                st.session_state.messages = []
                st.session_state.uploaded_docs = []
                st.session_state.uploader_key = 0
                st.rerun()

            except requests.exceptions.HTTPError:
                try:
                    notice("error", response.json().get("detail", "Login failed."))
                except (ValueError, UnboundLocalError):
                    notice("error", "Login failed.")
            except requests.exceptions.RequestException as error:
                notice("error", f"Could not connect to the backend: {error}")

    with register_tab:
        with st.form("register_form"):
            register_username = st.text_input(
                "Choose a username", key="register_username", placeholder="e.g. abebe_k"
            )
            register_password = st.text_input(
                "Choose a password (at least 8 characters)",
                type="password",
                key="register_password",
                placeholder="At least 8 characters",
            )
            register_submitted = st.form_submit_button(
                "Create account", use_container_width=True, type="primary"
            )

        if register_submitted:
            try:
                response = requests.post(
                    f"{API_BASE_URL}/register",
                    json={
                        "username": register_username,
                        "password": register_password,
                    },
                    timeout=30,
                )
                response.raise_for_status()
                notice("success", "Account created! Now log in using your new account.")

            except requests.exceptions.HTTPError:
                try:
                    notice("error", response.json().get("detail", "Registration failed."))
                except (ValueError, UnboundLocalError):
                    notice("error", "Registration failed.")
            except requests.exceptions.RequestException as error:
                notice("error", f"Could not connect to the backend: {error}")

    ui(
        """
        <div class="steps">
            <div class="step"><div class="step-num">🔒</div>
                <div class="step-title">Private by design</div>
                <div class="step-text">Your materials and chats belong to your account only.</div></div>
            <div class="step"><div class="step-num">📄</div>
                <div class="step-title">Bring your notes</div>
                <div class="step-text">Upload PDF or TXT lecture notes in seconds.</div></div>
            <div class="step"><div class="step-num">🎯</div>
                <div class="step-title">Answers with proof</div>
                <div class="step-text">Every answer shows the sources it came from.</div></div>
        </div>
        """
    )

    st.stop()


# ------------------------------------------------------------------
# SESSION STATE (separate chat history for each logged-in student)
# ------------------------------------------------------------------
if "conversations" not in st.session_state:
    st.session_state.conversations = load_history()
if "current_id" not in st.session_state:
    st.session_state.current_id = new_chat_id()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_docs" not in st.session_state:
    st.session_state.uploaded_docs = []
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0
if "agent_mode" not in st.session_state:
    st.session_state.agent_mode = "Study Chat"

# ------------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------------
with st.sidebar:
    ui(
        """
        <div class="side-brand">
            <div class="side-logo">🎓</div>
            <div><div class="side-name">ASTU Companion</div>
            <div class="side-tag">AI-powered study partner</div></div>
        </div>
        """
    )
    ui(
        f"""
        <div class="user-chip">
            <div class="user-avatar">S</div>
            <div><div class="user-name">Student #{html.escape(str(st.session_state.user_id))}</div>
            <div class="user-role">● Signed in</div></div>
        </div>
        """
    )
    st.markdown("### 🤖 Assistant Mode")
    st.session_state.agent_mode = st.radio(
    "Choose how the assistant works:",
    ["Study Chat", "Agent Mode"],
    key="assistant_mode_selector"
    )




    if st.button("✨  New conversation", key="new_chat", type="primary", use_container_width=True):
        start_new_conversation()
        st.rerun()

    # --- Study materials (upload) ---
    st.markdown('<div class="side-heading">📂 Study materials</div>', unsafe_allow_html=True)

    flash = st.session_state.pop("upload_flash", None)
    if flash:
        st.success(flash)

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["pdf", "txt"],
        label_visibility="collapsed",
        key=f"uploader_{st.session_state.uploader_key}",
    )

    if st.button("⬆️  Upload document", key="upload_btn", use_container_width=True):
        if uploaded_file is None:
            st.warning("Please select a document first.")
        else:
            with st.spinner("Uploading and processing..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/upload",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                uploaded_file.type or "application/octet-stream",
                            )
                        },
                        headers={"Authorization": f"Bearer {st.session_state.token}"},
                        timeout=300,
                    )
                    response.raise_for_status()
                    result = response.json()

                    if result["filename"] not in st.session_state.uploaded_docs:
                        st.session_state.uploaded_docs.append(result["filename"])
                    st.session_state.upload_flash = (
                        f"{result['message']} · {result['documents_processed']} part(s) processed"
                    )
                    st.session_state.uploader_key += 1
                    st.rerun()

                except requests.exceptions.RequestException as error:
                    st.error(f"Upload failed: {error}")

    if st.session_state.uploaded_docs:
        chips = "".join(
            f'<div class="doc-chip">✅ {html.escape(name)}</div>'
            for name in st.session_state.uploaded_docs
        )
        st.markdown(chips, unsafe_allow_html=True)

    # --- Quick questions ---
    st.markdown('<div class="side-heading">⚡ Quick questions</div>', unsafe_allow_html=True)
    for i, (icon, title, desc, prompt) in enumerate(SUGGESTIONS):
        if st.button(f"{icon}  {title}", key=f"side_suggest_{i}", help=desc, use_container_width=True):
            st.session_state.pending_question = prompt
            st.rerun()

    # --- Saved conversations ---
    st.markdown('<div class="side-heading">🕘 Previous conversations</div>', unsafe_allow_html=True)
    if not st.session_state.conversations:
        st.markdown('<div class="side-empty">No saved conversations yet.</div>', unsafe_allow_html=True)
    else:
        for conv in st.session_state.conversations:
            is_active = conv["id"] == st.session_state.current_id
            label = ("● " if is_active else "💬 ") + conv.get("title", "Conversation")
            col_open, col_del = st.columns([5, 1])
            with col_open:
                if st.button(label, key=f"open_{conv['id']}", use_container_width=True):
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
    ui(
        f"""
        <div class="stat-grid">
            <div class="stat"><div class="stat-num">{user_count}</div><div class="stat-lbl">Questions</div></div>
            <div class="stat"><div class="stat-num">{source_count}</div><div class="stat-lbl">Sources used</div></div>
        </div>
        """
    )

    if st.session_state.messages:
        st.download_button(
            "⬇️  Export conversation",
            data=conversation_as_text(),
            file_name="astu-study-conversation.txt",
            mime="text/plain",
            key="export_btn",
            use_container_width=True,
        )

    st.write("")
    if st.button("Log out", key="logout_button", use_container_width=True):
        save_current_conversation()
        for key in (
            "token",
            "user_id",
            "conversations",
            "current_id",
            "messages",
            "pending_question",
            "uploaded_docs",
            "uploader_key",
            "upload_flash",
        ):
            st.session_state.pop(key, None)
        st.rerun()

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
# MAIN AREA: WELCOME SCREEN OR CHAT HEADER
# ------------------------------------------------------------------
if not st.session_state.messages:
    ui(
        f"""
        <div class="hero">
            <span class="hero-badge">👋 {greeting()}, student</span>
            <div class="hero-title">What would you like<br>to learn today?</div>
            <div class="hero-sub">
                Ask questions about your course materials and get clear answers
                with the exact sources they came from.
            </div>
        </div>
        <div class="steps">
            <div class="step"><div class="step-num">1</div>
                <div class="step-title">Upload your notes</div>
                <div class="step-text">Add a PDF or TXT from the sidebar.</div></div>
            <div class="step"><div class="step-num">2</div>
                <div class="step-title">Ask anything</div>
                <div class="step-text">Type a question or pick a quick start.</div></div>
            <div class="step"><div class="step-num">3</div>
                <div class="step-title">Check the sources</div>
                <div class="step-text">Open Sources to verify every answer.</div></div>
        </div>
        <div class="section-label">Quick start</div>
        """
    )

    cols = st.columns(2)
    for i, (icon, title, desc, prompt) in enumerate(SUGGESTIONS):
        with cols[i % 2]:
            if st.button(f"{icon}  {title}\n\n{desc}", key=f"suggest_{i}", use_container_width=True):
                st.session_state.pending_question = prompt
                st.rerun()
else:
    title = html.escape(conversation_title(st.session_state.messages))
    total = len(st.session_state.messages)
    ui(
        f"""
        <div class="chat-header">
            <div>
                <div class="chat-title">💬 {title}</div>
                <div class="chat-sub">{total} messages · answers are based on your uploaded materials</div>
            </div>
            <span class="badge-live">● Secure session</span>
        </div>
        """
    )

# ------------------------------------------------------------------
# DISPLAY MESSAGES
# ------------------------------------------------------------------
for message in st.session_state.messages:
    avatar = "🧑‍🎓" if message["role"] == "user" else "🎓"

    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

        if message.get("tools_used"):
            with st.expander("🤖 Agent activity"):
                for tool in message["tools_used"]:
                    st.write("•", tool)

        if message.get("sources"):
            render_sources(message["sources"])

# ------------------------------------------------------------------
# PROCESS QUESTION
# ------------------------------------------------------------------
if question:

    with st.chat_message("assistant", avatar="🎓"):

        with st.spinner("Searching your study materials..."):

            try:

                is_agent = st.session_state.agent_mode == "Agent Mode"

                endpoint = (
                    f"{API_BASE_URL}/agent"
                    if is_agent
                    else BACKEND_URL
                )

                request_data = {"question": question}

                if is_agent:
                    request_data["history"] = [
                        {
                            "role": message["role"],
                            "content": message["content"]
                        }
                        for message in st.session_state.messages[:-1]
                    ]

                response = requests.post(
                    endpoint,
                    json=request_data,
                    headers={
                        "Authorization": f"Bearer {st.session_state.token}"
                    },
                    timeout=300
                )

                response.raise_for_status()

                result = response.json()

                answer = result["answer"]
                sources = result.get("sources", [])
                tools_used = result.get("tools_used", [])

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "tools_used": tools_used
                })
                save_current_conversation()
                st.rerun()
            except requests.exceptions.RequestException as error:

                save_current_conversation()

                st.error(
                    f"⚠️ Backend connection failed. Make sure the server is running "
                    f"on {API_BASE_URL}.\n\nDetails: {error}"
                )
       
