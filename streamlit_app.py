# streamlit_app.py — ResearchPal 2.0 (Premium 2026 UI)
import os
import re
import json
from datetime import datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv
from streamlit_option_menu import option_menu
from st_aggrid import AgGrid, GridOptionsBuilder
from letta_client import Letta

import research_assistant as ra
from research_assistant import ResearchAssistant, ResearchDatabase

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchPal · AI Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# GLOBAL CSS — Premium Dark 2026 Design
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── FONT IMPORT ─────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;700&display=swap');

/* ── CSS VARIABLES ───────────────────────── */
:root {
  --bg:          #0A0F1E;
  --surface:     #111827;
  --surface2:    #1A2236;
  --border:      rgba(255,255,255,0.07);
  --text:        #E2E8F0;
  --text-muted:  #64748B;
  --accent:      #6366F1;
  --accent2:     #22D3EE;
  --accent3:     #A78BFA;
  --success:     #10B981;
  --danger:      #EF4444;
  --glow:        rgba(99,102,241,0.35);
}

/* ── GLOBAL RESET ────────────────────────── */
*, *::before, *::after { box-sizing: border-box; }
#MainMenu, footer, header { visibility: hidden; }

/* ── ROOT APP BACKGROUNDS ────────────────── */
[data-testid="stAppViewContainer"] {
  background-color: var(--bg) !important;
}
[data-testid="stAppViewContainer"] > .main {
  background-color: var(--bg) !important;
}
.main .block-container {
  padding: 2rem 2.5rem 4rem;
  max-width: 1400px;
}
[data-testid="stHeader"] {
  background-color: transparent !important;
}
[data-testid="stToolbar"] {
  right: 2rem !important;
}

/* ── SIDEBAR ─────────────────────────────── */
[data-testid="stSidebar"] {
  background-color: var(--surface) !important;
  border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebarContent"] {
  background-color: var(--surface) !important;
}

/* ── BLOCK ELEMENTS ──────────────────────── */
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stVerticalBlock"] {
  background: transparent !important;
}

/* ── EXPANDER / DETAILS ──────────────────── */
[data-testid="stExpander"] {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 14px !important;
}
[data-testid="stExpander"] summary {
  color: var(--text) !important;
  font-weight: 500 !important;
}

/* ── SELECT BOX DROPDOWN ─────────────────── */
[data-baseweb="select"] > div {
  background-color: var(--surface2) !important;
  border-color: var(--border) !important;
  border-radius: 12px !important;
  color: var(--text) !important;
}
[data-baseweb="popover"] {
  background-color: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
}
[data-baseweb="option"]:hover {
  background-color: var(--surface2) !important;
}

/* ── RADIO BUTTONS ───────────────────────── */
[data-testid="stRadio"] label { color: var(--text) !important; }

/* ── SPINNER ─────────────────────────────── */
[data-testid="stSpinner"] { color: var(--accent) !important; }

/* ── METRIC / STAT CARDS ─────────────────── */
.stat-card {
  background: linear-gradient(135deg, var(--surface2) 0%, #1E293B 100%);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 1.6rem;
  text-align: center;
  position: relative;
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.stat-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 20px 40px rgba(0,0,0,0.4), 0 0 0 1px var(--accent), inset 0 1px 0 rgba(255,255,255,0.05);
}
.stat-card::before {
  content: '';
  position: absolute;
  top: -40%; left: -40%;
  width: 180%; height: 180%;
  background: radial-gradient(circle, var(--glow) 0%, transparent 60%);
  opacity: 0;
  transition: opacity 0.4s ease;
}
.stat-card:hover::before { opacity: 1; }
.stat-card .value {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 3rem;
  font-weight: 700;
  color: #FFF;
  letter-spacing: -0.03em;
  line-height: 1;
  margin: 0.5rem 0 0.25rem;
}
.stat-card .label {
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: var(--text-muted);
}
.stat-card .icon { font-size: 1.6rem; margin-bottom: 0.25rem; }

/* ── GLASSMORPHIC CARDS ──────────────────── */
.glass-card {
  background: rgba(17, 24, 39, 0.7);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 1.5rem;
  margin-bottom: 1rem;
  transition: border-color 0.3s ease, box-shadow 0.3s ease, transform 0.3s ease;
}
.glass-card:hover {
  border-color: rgba(99,102,241,0.4);
  box-shadow: 0 8px 32px rgba(99,102,241,0.15);
  transform: translateY(-3px);
}

/* ── PAPER CARDS ─────────────────────────── */
.paper-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 18px;
  padding: 1.5rem;
  margin-bottom: 1.1rem;
  position: relative;
  overflow: hidden;
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}
.paper-card::after {
  content: '';
  position: absolute;
  top: 0; left: 0;
  width: 4px; height: 100%;
  background: linear-gradient(180deg, var(--accent), var(--accent2));
  border-radius: 4px 0 0 4px;
  opacity: 0;
  transition: opacity 0.3s ease;
}
.paper-card:hover { border-color: rgba(99,102,241,0.5); transform: translateX(4px); box-shadow: -4px 0 20px var(--glow); }
.paper-card:hover::after { opacity: 1; }
.paper-title { font-family: 'Space Grotesk', sans-serif; font-size: 1.1rem; font-weight: 600; color: #F1F5F9; line-height: 1.4; margin-bottom: 0.6rem; }
.paper-authors { font-size: 0.85rem; color: var(--text-muted); margin-bottom: 0.5rem; display: flex; align-items: center; gap: 0.3rem; }
.paper-year { font-size: 0.8rem; color: var(--accent2); font-weight: 600; margin-bottom: 0.5rem; }
.paper-tags { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 0.8rem; }
.tag {
  background: rgba(99,102,241,0.12);
  color: var(--accent3);
  border: 1px solid rgba(99,102,241,0.2);
  padding: 0.2rem 0.7rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 500;
  letter-spacing: 0.02em;
  transition: background 0.2s;
}
.tag:hover { background: rgba(99,102,241,0.25); }

/* ── SECTION HEADING ─────────────────────── */
.section-heading {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1.4rem;
  font-weight: 700;
  color: #F1F5F9;
  display: flex;
  align-items: center;
  gap: 0.6rem;
  margin-bottom: 1.2rem;
  letter-spacing: -0.01em;
}

/* ── GRADIENT BADGE ──────────────────────── */
.gradient-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  background: linear-gradient(90deg, rgba(99,102,241,0.2), rgba(34,211,238,0.2));
  border: 1px solid rgba(99,102,241,0.3);
  color: var(--accent3);
  padding: 0.3rem 0.9rem;
  border-radius: 9999px;
  font-size: 0.78rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

/* ── NOTE CARDS ──────────────────────────── */
.note-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 1.2rem 1.4rem;
  margin-bottom: 0.8rem;
  transition: border-color 0.3s;
}
.note-card:hover { border-color: rgba(99, 102, 241, 0.4); }

/* ── BUTTON OVERRIDES ────────────────────── */
.stButton > button {
  background: var(--surface2) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
  font-weight: 500 !important;
  font-size: 0.88rem !important;
  padding: 0.5rem 1.2rem !important;
  transition: all 0.25s ease !important;
}
.stButton > button:hover {
  background: var(--surface) !important;
  border-color: var(--accent) !important;
  color: #FFF !important;
  box-shadow: 0 0 16px var(--glow) !important;
  transform: translateY(-2px) !important;
}

/* ── INPUTS ──────────────────────────────── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
  background: var(--surface2) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 3px var(--glow) !important;
}

/* ── TABS ────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
  background: var(--surface) !important;
  border-radius: 12px !important;
  padding: 4px !important;
  border: 1px solid var(--border) !important;
  gap: 2px !important;
}
.stTabs [data-baseweb="tab"] {
  background: transparent !important;
  color: var(--text-muted) !important;
  border-radius: 10px !important;
  font-weight: 500 !important;
  font-size: 0.9rem !important;
  padding: 8px 20px !important;
}
.stTabs [aria-selected="true"] {
  background: linear-gradient(135deg, var(--accent), var(--accent3)) !important;
  color: white !important;
  box-shadow: 0 4px 12px var(--glow) !important;
}

/* ── CHAT MESSAGES ───────────────────────── */
[data-testid="stChatMessage"] {
  background: var(--surface2) !important;
  border: 1px solid var(--border) !important;
  border-radius: 16px !important;
  padding: 0.8rem 1rem !important;
  margin-bottom: 0.6rem !important;
}
/* User messages get a subtle indigo tint */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
  background: rgba(99, 102, 241, 0.08) !important;
  border-color: rgba(99, 102, 241, 0.2) !important;
}

/* ── CHAT INPUT ───────────────────────────── */
[data-testid="stChatInput"] {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 16px !important;
}
[data-testid="stChatInput"]:focus-within {
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 3px var(--glow) !important;
}
[data-testid="stChatInputTextArea"] {
  background: transparent !important;
  color: var(--text) !important;
}

/* ── STREAMLIT METRIC ────────────────────── */
[data-testid="stMetric"] { background: transparent !important; }
[data-testid="stMetricValue"] { color: #FFF !important; font-family: 'Space Grotesk', sans-serif !important; }

/* ── DIVIDER ─────────────────────────────── */
hr { border-color: var(--border) !important; }

/* ── SCROLLBAR ───────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--surface2); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent); }

/* ── PLOTLY CHARTS ───────────────────────── */
.js-plotly-plot { border-radius: 16px; overflow: hidden; }

/* ── EXPANDER ────────────────────────────── */
details {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 14px !important;
  padding: 0.5rem 1rem !important;
  margin-bottom: 0.5rem !important;
}
summary { color: var(--text) !important; font-weight: 500 !important; cursor: pointer; }

/* ── DOWNLOAD BUTTON ─────────────────────── */
.stDownloadButton > button {
  background: linear-gradient(135deg, var(--accent), var(--accent3)) !important;
  color: white !important;
  border: none !important;
  box-shadow: 0 4px 12px var(--glow) !important;
}
.stDownloadButton > button:hover { opacity: 0.9 !important; transform: translateY(-2px) !important; }

/* ── LINK BUTTON ─────────────────────────── */
.stLinkButton > a {
  background: var(--surface2) !important;
  color: var(--accent2) !important;
  border: 1px solid rgba(34,211,238,0.3) !important;
  border-radius: 10px !important;
  font-weight: 500 !important;
  font-size: 0.85rem !important;
  text-decoration: none !important;
  transition: all 0.25s !important;
}
.stLinkButton > a:hover { background: rgba(34,211,238,0.1) !important; transform: translateY(-2px) !important; }

/* ── TOAST / SUCCESS / ERROR ─────────────── */
.stAlert { background: var(--surface2) !important; border-radius: 12px !important; border: 1px solid var(--border) !important; }

/* ── ANIMATED GRADIENT TOP BORDER ─────────── */
@keyframes borderGlow {
  0%, 100% { background-position: 0% 50%; }
  50%       { background-position: 100% 50%; }
}
.glow-border {
  height: 3px;
  background: linear-gradient(90deg, var(--accent), var(--accent2), var(--accent3), var(--accent));
  background-size: 300% 300%;
  animation: borderGlow 4s ease infinite;
  border-radius: 0 0 8px 8px;
  margin-bottom: 2rem;
}

/* ── PULSE DOT  ──────────────────────────── */
@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50%       { opacity: 0.4; transform: scale(0.8); }
}
.pulse-dot {
  width: 8px; height: 8px;
  background: var(--success);
  border-radius: 50%;
  display: inline-block;
  animation: pulse 2s ease-in-out infinite;
  margin-right: 6px;
}

/* ── FADE IN ANIMATION ───────────────────── */
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}
.fade-up { animation: fadeUp 0.5s ease both; }
.fade-up-1 { animation-delay: 0.05s; }
.fade-up-2 { animation-delay: 0.1s; }
.fade-up-3 { animation-delay: 0.15s; }
.fade-up-4 { animation-delay: 0.2s; }

/* ── HEADER LOGO ─────────────────────────── */
.logo-text {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 2.6rem;
  font-weight: 800;
  letter-spacing: -0.04em;
  background: linear-gradient(135deg, #FFF 30%, var(--accent2) 70%, var(--accent3));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.logo-sub {
  font-size: 1rem;
  color: var(--text-muted);
  font-weight: 400;
  letter-spacing: 0.02em;
}

/* ── QUICK ACTION CARD ───────────────────── */
.qa-btn {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 0.8rem 1rem;
  cursor: pointer;
  transition: all 0.25s ease;
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--text);
  width: 100%;
  margin-bottom: 0.5rem;
}
.qa-btn:hover {
  border-color: var(--accent);
  background: rgba(99,102,241,0.08);
  color: #FFF;
  box-shadow: 0 4px 16px var(--glow);
}
/* ══════════════════════════════════════════════
   COMPREHENSIVE VISIBILITY FIXES
   Target every Streamlit element that renders
   with low-contrast text in dark mode.
══════════════════════════════════════════════ */

/* All markdown text — paragraphs, list items, spans */
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stMarkdownContainer"] div,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] em {
  color: #CBD5E1 !important;
}

/* Markdown headings */
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] h5 {
  color: #F1F5F9 !important;
  font-family: 'Space Grotesk', sans-serif !important;
}

/* Widget labels (field labels above inputs like "Username", "Note Content") */
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] div,
.stTextInput label,
.stTextArea label,
.stSelectbox label,
.stRadio label,
label {
  color: #94A3B8 !important;
  font-size: 0.82rem !important;
  font-weight: 500 !important;
  letter-spacing: 0.03em !important;
}

/* Input VALUES (make sure typed text is bright white) */
.stTextInput input,
.stTextArea textarea,
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
  color: #F1F5F9 !important;
  font-size: 0.92rem !important;
}

/* Placeholder text */
.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
  color: #475569 !important;
}

/* Chat message text — the actual message content */
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] div,
[data-testid="stChatMessage"] li {
  color: #E2E8F0 !important;
}

/* Chat input placeholder */
[data-testid="stChatInputTextArea"]::placeholder {
  color: #475569 !important;
}
[data-testid="stChatInputTextArea"] {
  color: #F1F5F9 !important;
}

/* Section headings rendered by st.markdown (e.g. "### 💬 Research Assistant") */
.section-heading,
h1, h2, h3, h4 {
  color: #F1F5F9 !important;
}

/* Expander header text */
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary {
  color: #CBD5E1 !important;
  font-weight: 600 !important;
}
/* Expander content text */
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {
  color: #94A3B8 !important;
}

/* Subheaders and bold markdown */
[data-testid="stHeadingWithActionElements"] span,
[data-testid="stHeadingWithActionElements"] {
  color: #F1F5F9 !important;
}

/* Metric values and labels */
[data-testid="stMetricValue"] {
  color: #FFFFFF !important;
  font-size: 2rem !important;
}
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] {
  color: #64748B !important;
  font-size: 0.8rem !important;
  text-transform: uppercase !important;
  letter-spacing: 0.08em !important;
}

/* Selectbox selected value text */
[data-baseweb="select"] span,
[data-baseweb="select"] div {
  color: #E2E8F0 !important;
}

/* Radio options */
[data-testid="stRadio"] span {
  color: #CBD5E1 !important;
}

/* Tab text (non-selected) */
[data-baseweb="tab"] span {
  color: #94A3B8 !important;
}
[aria-selected="true"] span {
  color: #FFFFFF !important;
}

/* Write/text renders */
.stWrite p,
[data-testid="stText"] {
  color: #CBD5E1 !important;
}

/* Info / warning / error / success message boxes */
[data-testid="stAlertContainer"] p,
[data-testid="stAlertContainer"] span {
  color: #E2E8F0 !important;
}

/* Button text always bright */
.stButton > button span,
.stButton > button p,
.stButton > button {
  color: #CBD5E1 !important;
}
.stButton > button:hover span,
.stButton > button:hover {
  color: #FFFFFF !important;
}

/* st.write() / st.markdown() that renders inside a column or container */
[data-testid="stVerticalBlock"] p,
[data-testid="stVerticalBlock"] span,
[data-testid="column"] p {
  color: #CBD5E1 !important;
}

/* Strong tags for bold text visibility */
strong, b {
  color: #F1F5F9 !important;
}

/* Tables */
table { color: #CBD5E1 !important; }
th { color: #94A3B8 !important; }
td { color: #CBD5E1 !important; }

/* ── OPTION MENU (streamlit-option-menu) ─── */
/* Strip the white card + border that wraps the nav */
[data-testid="stSidebar"] [data-testid="stHtml"] iframe { display: none; }

/* The component wrapper that gets a light surface */
[data-testid="stSidebar"] .element-container,
[data-testid="stSidebar"] .st-emotion-cache-1gulkj5,
[data-testid="stSidebar"] .st-emotion-cache-pkbazv,
[data-testid="stSidebar"] div[data-testid="stCustomComponentV1"] {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
}
/* The iframe itself (streamlit-option-menu uses an iframe-less approach, but the container) */
[data-testid="stSidebar"] iframe {
  background: transparent !important;
}
/* Target any remaining white/light card inside sidebar */
[data-testid="stSidebar"] .stBlock,
[data-testid="stSidebar"] [class*="st-emotion-cache"] > div {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}
/* The option menu nav element rendered as a Streamlit component */
[data-testid="stSidebar"] nav {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
  margin: 0 !important;
}
[data-testid="stSidebar"] nav ul,
[data-testid="stSidebar"] nav li a,
[data-testid="stSidebar"] nav li {
  background: transparent !important;
}

</style>

""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# ENV & SESSION STATE
# ─────────────────────────────────────────────
load_dotenv()

def _init_state(key, default):
    if key not in st.session_state:
        st.session_state[key] = default

_init_state("letta_client", None)
_init_state("letta_project", os.getenv("LETTA_PROJECT", "default-project"))
_init_state("letta_api_key", os.getenv("LETTA_API_KEY", ""))
_init_state("letta_agent_id", os.getenv("LETTA_AGENT_ID", ""))
_init_state("letta_base_url", os.getenv("LETTA_BASE_URL", ""))
_init_state("research_db", ResearchDatabase())
_init_state("chat_history", [])
_init_state("selected_view", "Chat")

# Init assistant after db is ready
if "assistant" not in st.session_state:
    st.session_state.assistant = ResearchAssistant(st.session_state.research_db)

# ─────────────────────────────────────────────
# LETTA CLOUD BINDING
# ─────────────────────────────────────────────
def _clean_letta_text(text: str) -> str:
    """Remove internal Letta JSON tool artifacts from text."""
    text = text.replace(",'request_heartbeat':false}", "")
    text = text.replace(",\"request_heartbeat\":false}", "")
    text = text.replace("{'request_heartbeat': false}", "")
    text = text.replace("{\"request_heartbeat\": false}", "")
    text = re.sub(r",?\s*['\"]request_heartbeat['\"]\s*:\s*false\s*\}?", "", text)
    return text.strip()

def letta_insights_cloud(prompt: str) -> str:
    try:
        if st.session_state.letta_client is None:
            return "Letta Cloud is not configured yet. Please add your API key in **Settings → API Configuration**."
        resp = st.session_state.letta_client.agents.messages.create(
            agent_id=st.session_state.letta_agent_id,
            messages=[{"role": "user", "content": prompt}],
        )
        out = []
        for m in resp.messages:
            c = getattr(m, "content", "")
            if isinstance(c, list):
                for item in c:
                    t = getattr(item, "text", None)
                    if t:
                        out.append(t.strip())
            elif isinstance(c, str):
                if c.strip().startswith("{") and "request_heartbeat" in c:
                    continue
                out.append(c.strip())
        return _clean_letta_text("\n".join(filter(None, out))) or "No content returned."
    except Exception as e:
        return f"⚠️ Letta Cloud error: {e}"

def bind_cloud_client():
    kwargs = dict(
        token=st.session_state.letta_api_key,
        project=st.session_state.letta_project,
    )
    if st.session_state.letta_base_url.strip():
        kwargs["base_url"] = st.session_state.letta_base_url.strip()
    st.session_state.letta_client = Letta(**kwargs)
    ra.letta_insights = letta_insights_cloud


# ─────────────────────────────────────────────
# HELPER: RENDER HEADER
# ─────────────────────────────────────────────
def render_header():
    """Animated gradient top border + centered logo."""
    st.markdown("<div class='glow-border'></div>", unsafe_allow_html=True)
    col = st.columns([1, 2, 1])[1]
    with col:
        connected = st.session_state.letta_client is not None
        status_html = (
            "<span class='pulse-dot'></span><span style='color:#10B981;font-size:0.8rem;font-weight:600;'>AI Connected</span>"
            if connected else
            "<span style='color:#64748B;font-size:0.8rem;'>Not connected · Configure in Settings</span>"
        )
        st.markdown(f"""
        <div style='text-align:center; padding: 0.5rem 0 1.5rem;' class='fade-up'>
          <div class='logo-text'>🔬 ResearchPal</div>
          <div class='logo-sub' style='margin-top:0.25rem;'>Your AI-Powered Academic Research Assistant</div>
          <div style='margin-top:0.8rem; display:flex; justify-content:center; align-items:center; gap:0.5rem;'>
            <div class='gradient-badge'>✦ Letta AI · arXiv · 2026</div>
            <div style='margin-left:0.8rem; display:flex; align-items:center; gap:0.25rem;'>{status_html}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HELPER: RENDER SIDEBAR
# ─────────────────────────────────────────────
def render_sidebar() -> str:
    with st.sidebar:
        st.markdown("""
        <div style='padding: 1.2rem 0 0.5rem; display:flex; align-items:center; gap:0.5rem;'>
          <span style='font-size:1.4rem;'>🔬</span>
          <span style='font-family:"Space Grotesk",sans-serif; font-size:1.1rem; font-weight:700; background:linear-gradient(135deg,#FFF,#22D3EE); -webkit-background-clip:text; -webkit-text-fill-color:transparent;'>ResearchPal</span>
        </div>
        <div style='font-size:0.75rem; color:#475569; margin-bottom:1.5rem; padding-left:0.1rem; letter-spacing:0.05em; text-transform:uppercase;'>v 2.0 · 2026</div>
        """, unsafe_allow_html=True)

        selected = option_menu(
            menu_title="Navigation",
            options=["Chat Assistant", "Paper Library", "Research Notes", "Analytics", "Settings"],
            icons=["chat-dots-fill", "journals", "journal-text", "bar-chart-fill", "gear-fill"],
            menu_icon="grid-fill",
            default_index=0,
            styles={
                "container": {
                    "padding": "0",
                    "background-color": "#111827",   # exact --surface match
                    "border": "none",
                    "box-shadow": "none",
                },
                "menu-title": {
                    "color": "#475569",
                    "font-size": "0.7rem",
                    "font-weight": "600",
                    "text-transform": "uppercase",
                    "letter-spacing": "0.1em",
                    "margin-bottom": "0.4rem",
                    "padding": "0 4px",
                },
                "icon": {"color": "#6366F1", "font-size": "15px"},
                "nav-link": {
                    "font-size": "0.88rem",
                    "text-align": "left",
                    "padding": "9px 12px",
                    "border-radius": "10px",
                    "margin": "1px 0",
                    "color": "#64748B",
                    "font-weight": "500",
                    "--hover-color": "#1A2236",
                },
                "nav-link-selected": {
                    "background-color": "#1A2236",
                    "color": "#A78BFA",
                    "font-weight": "600",
                    "border-left": "3px solid #6366F1",
                    "border-radius": "0 10px 10px 0",
                },
            },
        )

        st.markdown("<hr style='margin:1.2rem 0; border-color:rgba(255,255,255,0.06);'>", unsafe_allow_html=True)

        # Stats
        db = st.session_state.research_db
        papers_count = len(db.get_all_papers())
        notes_count  = len(db.data.get("notes", []))
        topics_count = len(db.get_topics())

        st.markdown("""
        <div style='font-size:0.7rem; color:#475569; font-weight:600; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:0.8rem;'>Research Stats</div>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        def _stat_card(col, icon, label, value):
            col.markdown(f"""
            <div class='stat-card fade-up' style='padding:1rem;'>
              <div class='icon'>{icon}</div>
              <div class='value' style='font-size:1.8rem;'>{value}</div>
              <div class='label' style='font-size:0.7rem;'>{label}</div>
            </div>
            """, unsafe_allow_html=True)

        _stat_card(c1, "📄", "Papers",  papers_count)
        _stat_card(c2, "📝", "Notes",   notes_count)
        _stat_card(c1, "🏷️", "Topics",  topics_count)
        _stat_card(c2, "⚡", "Active",  "Today")

    return selected


# ─────────────────────────────────────────────
# VIEW: CHAT INTERFACE
# ─────────────────────────────────────────────
def show_chat_interface():
    c_main, c_side = st.columns([5, 2], gap="large")

    with c_main:
        st.markdown("<div class='section-heading fade-up'>💬 Research Assistant</div>", unsafe_allow_html=True)

        # Welcome state
        if not st.session_state.chat_history:
            st.markdown("""
            <div class='glass-card fade-up' style='text-align:center; padding:2.5rem;'>
              <div style='font-size:3rem; margin-bottom:1rem;'>🤖</div>
              <div style='font-family:"Space Grotesk",sans-serif; font-size:1.4rem; font-weight:700; color:#F1F5F9; margin-bottom:0.5rem;'>Hello, Researcher!</div>
              <div style='color:#64748B; font-size:0.95rem; max-width:480px; margin:0 auto; line-height:1.6;'>
                I'm ResearchPal, your AI research co-pilot. Ask me to search arXiv, summarize papers, manage your library, or explore any academic topic.
              </div>
              <div style='display:flex; justify-content:center; gap:0.6rem; margin-top:1.5rem; flex-wrap:wrap;'>
                <span class='tag' style='cursor:default;'>🔍 Search arXiv</span>
                <span class='tag' style='cursor:default;'>📚 Add Papers</span>
                <span class='tag' style='cursor:default;'>📝 Take Notes</span>
                <span class='tag' style='cursor:default;'>🧠 AI Summaries</span>
              </div>
            </div>
            """, unsafe_allow_html=True)

        # Chat history
        chat_box = st.container(height=500, border=False)
        with chat_box:
            for msg in st.session_state.chat_history:
                avatar = "🧑‍🔬" if msg["role"] == "user" else "🤖"
                with st.chat_message(msg["role"], avatar=avatar):
                    st.markdown(msg["content"])

        # Input
        user_input = st.chat_input("Ask about papers, search arXiv, request summaries…")
        if user_input:
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            with chat_box:
                with st.chat_message("user", avatar="🧑‍🔬"):
                    st.markdown(user_input)

            with st.spinner(""):
                response = st.session_state.assistant.process_message(user_input)

            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.rerun()

    with c_side:
        st.markdown("<div class='section-heading fade-up'>⚡ Quick Actions</div>", unsafe_allow_html=True)

        qa_actions = [
            ("🔎 Search arXiv",     "What topic should I search on arXiv?"),
            ("📝 Add a Paper",      "Please paste the paper details (title, authors, url, year, tags)."),
            ("📋 View All Papers",  None),
            ("🗑️ Clear Chat",       None),
        ]
        for label, msg in qa_actions:
            if st.button(label, use_container_width=True):
                if label == "🗑️ Clear Chat":
                    st.session_state.chat_history = []
                elif label == "📋 View All Papers":
                    papers = st.session_state.research_db.get_all_papers()
                    resp = st.session_state.assistant._format_paper_list(papers)
                    st.session_state.chat_history.append({"role": "assistant", "content": f"Here are all papers in your database:\n\n{resp}"})
                else:
                    st.session_state.chat_history.append({"role": "assistant", "content": msg})
                st.rerun()

        st.markdown("<hr style='margin:1rem 0; border-color:rgba(255,255,255,0.06);'>", unsafe_allow_html=True)
        st.markdown("<div class='section-heading' style='font-size:1rem; margin-bottom:0.8rem;'>📚 Recent Papers</div>", unsafe_allow_html=True)

        recent = st.session_state.research_db.get_all_papers()[-3:]
        if recent:
            for p in reversed(recent):
                with st.expander(p["title"][:42] + ("…" if len(p["title"]) > 42 else "")):
                    st.markdown(f"**Authors:** {', '.join(p['authors'][:2])}")
                    st.markdown(f"**Year:** {p['year']}")
                    st.markdown(f"**Tags:** {', '.join(p['tags'][:3])}")
        else:
            st.markdown("<div style='color:#475569; font-size:0.85rem; text-align:center; padding:1rem;'>No papers yet</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# VIEW: PAPER LIBRARY
# ─────────────────────────────────────────────
def show_paper_library():
    st.markdown("<div class='section-heading fade-up'>📚 Paper Library</div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns([3, 1.2, 1])
    with c1:
        search_query = st.text_input("🔍", placeholder="Search by title, author, keyword, or tag…", label_visibility="collapsed")
    with c2:
        sort_by = st.selectbox("Sort", ["Recent", "Title", "Year", "Author"], label_visibility="collapsed")
    with c3:
        view_mode = st.radio("View", ["Cards", "Table"], horizontal=True, label_visibility="collapsed")

    db = st.session_state.research_db
    papers = db.search_papers(search_query) if search_query else db.get_all_papers()

    sort_key = {
        "Recent": lambda x: x.get("added_at", ""),
        "Title":  lambda x: x["title"],
        "Year":   lambda x: x["year"],
        "Author": lambda x: x["authors"][0] if x["authors"] else "",
    }
    papers = sorted(papers, key=sort_key[sort_by], reverse=(sort_by in ["Recent", "Year"]))

    if not papers:
        st.markdown("""
        <div class='glass-card' style='text-align:center; padding:3rem;'>
          <div style='font-size:2.5rem; margin-bottom:0.8rem;'>📭</div>
          <div style='color:#64748B; font-size:0.95rem;'>No papers found. Start adding papers via the Chat Assistant!</div>
        </div>
        """, unsafe_allow_html=True)
        return

    if view_mode == "Cards":
        cols = st.columns(2, gap="medium")
        for idx, p in enumerate(papers):
            with cols[idx % 2]:
                tags_html = "".join(f"<span class='tag'>{t}</span>" for t in p["tags"][:4])
                st.markdown(f"""
                <div class='paper-card fade-up fade-up-{(idx % 4) + 1}'>
                  <div class='paper-title'>{p['title']}</div>
                  <div class='paper-authors'>👤 {', '.join(p['authors'][:3])}{'…' if len(p['authors']) > 3 else ''}</div>
                  <div class='paper-year'>📅 {p['year']}</div>
                  <div class='paper-tags'>{tags_html}</div>
                </div>
                """, unsafe_allow_html=True)
                b1, b2, b3 = st.columns(3)
                with b1:
                    if st.button("🔍 View", key=f"view_{p.get('id', idx)}"):
                        show_paper_details(p)
                with b2:
                    if st.button("✏️ Notes", key=f"notes_{p.get('id', idx)}"):
                        st.session_state.selected_paper = p.get("id")
                with b3:
                    if p.get("url"):
                        st.link_button("📄 PDF", p["url"])
    else:
        if papers:
            df = pd.DataFrame(papers)
            df["authors"] = df["authors"].apply(lambda x: ", ".join(x[:2]) + ("…" if len(x) > 2 else ""))
            df["tags"] = df["tags"].apply(lambda x: ", ".join(x))
            gb = GridOptionsBuilder.from_dataframe(df[["title", "authors", "year", "tags"]])
            gb.configure_default_column(resizable=True, filterable=True, sortable=True)
            gb.configure_selection("single")
            AgGrid(df[["title", "authors", "year", "tags"]], gridOptions=gb.build(), height=450, theme="balham-dark")


# ─────────────────────────────────────────────
# VIEW: RESEARCH NOTES
# ─────────────────────────────────────────────
def show_research_notes():
    st.markdown("<div class='section-heading fade-up'>📝 Research Notes</div>", unsafe_allow_html=True)

    with st.expander("➕ Create New Note", expanded=False):
        db = st.session_state.research_db
        paper_opts = ["General Note"] + [f"{p['id']}: {p['title'][:50]}…" for p in db.get_all_papers()]
        sel = st.selectbox("Related Paper", paper_opts)
        note_content = st.text_area("Note Content", height=130, placeholder="Write your insights, observations, or questions here…")
        note_tags = st.text_input("Tags", placeholder="e.g. methodology, deep-learning, important")
        if st.button("💾 Save Note", type="primary"):
            paper_id = None if sel == "General Note" else int(sel.split(":")[0])
            tags = [t.strip() for t in note_tags.split(",") if t.strip()]
            if note_content:
                db.add_note(paper_id=paper_id, content=note_content, tags=tags)
                st.success("✅ Note saved successfully!")
                st.rerun()

    st.markdown("---")

    notes = st.session_state.research_db.data.get("notes", [])
    c1, c2 = st.columns([3, 1])
    with c1:
        search_notes = st.text_input("🔍", placeholder="Search notes by keyword or tag…", label_visibility="collapsed")
    with c2:
        filt = st.selectbox("Filter", ["All"] + [f"{p['id']}: {p['title'][:28]}…" for p in st.session_state.research_db.get_all_papers()], label_visibility="collapsed")

    filtered = notes
    if search_notes:
        s = search_notes.lower()
        filtered = [n for n in filtered if s in n["content"].lower() or any(s in t.lower() for t in n.get("tags", []))]
    if filt != "All":
        pid = int(filt.split(":")[0])
        filtered = [n for n in filtered if n.get("paper_id") == pid]

    if not filtered:
        st.markdown("<div class='glass-card' style='text-align:center; padding:2.5rem; color:#64748B;'>No notes found</div>", unsafe_allow_html=True)
        return

    for n in reversed(filtered):
        paper_title = "General Note"
        if n.get("paper_id"):
            p = st.session_state.research_db.get_paper(n["paper_id"])
            if p:
                paper_title = p["title"]
        tags_html = "".join(f"<span class='tag'>{t}</span>" for t in n.get("tags", []))
        created = n.get("created_at", "")[:10]
        st.markdown(f"""
        <div class='note-card fade-up'>
          <div style='display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:0.6rem;'>
            <div style='font-size:0.8rem; color:#6366F1; font-weight:600;'>📄 {paper_title}</div>
            <div style='font-size:0.75rem; color:#475569;'>{created}</div>
          </div>
          <div style='color:#CBD5E1; font-size:0.92rem; line-height:1.6;'>{n['content']}</div>
          <div style='margin-top:0.8rem; display:flex; gap:0.4rem; flex-wrap:wrap;'>{tags_html}</div>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# VIEW: ANALYTICS
# ─────────────────────────────────────────────
_PLOTLY_BASE = dict(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#94A3B8", family="Inter"),
    margin=dict(l=10, r=10, t=36, b=10),
    hoverlabel=dict(bgcolor="#1A2236", font_color="#E2E8F0", font_size=13),
)

def show_analytics():
    st.markdown("<div class='section-heading fade-up'>📊 Analytics Dashboard</div>", unsafe_allow_html=True)

    db = st.session_state.research_db
    papers = db.get_all_papers()
    notes  = db.data.get("notes", [])

    if not papers:
        st.markdown("""
        <div class='glass-card' style='text-align:center; padding:3rem;'>
          <div style='font-size:2.5rem; margin-bottom:0.8rem;'>📈</div>
          <div style='color:#64748B;'>Add some papers to unlock your analytics dashboard.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    # KPI row
    authors = {a for p in papers for a in p["authors"]}
    kpis = [
        ("📄", "Papers",         len(papers),      "Total in library"),
        ("📝", "Notes",          len(notes),        "Total annotations"),
        ("👤", "Authors",        len(authors),      "Unique researchers"),
        ("🏷️", "Topics",         len(db.get_topics()), "Research areas"),
    ]
    cols = st.columns(4, gap="medium")
    for col, (icon, label, val, sub) in zip(cols, kpis):
        col.markdown(f"""
        <div class='stat-card fade-up'>
          <div class='icon'>{icon}</div>
          <div class='value'>{val}</div>
          <div class='label'>{label}</div>
          <div style='font-size:0.7rem; color:#334155; margin-top:0.3rem;'>{sub}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Charts row 1
    ch1, ch2 = st.columns(2, gap="medium")
    with ch1:
        years = [p["year"] for p in papers]
        yc = pd.Series(years).value_counts().sort_index()
        fig = go.Figure(go.Bar(
            x=list(yc.index), y=list(yc.values),
            marker=dict(
                color=list(yc.values),
                colorscale=[[0, "#6366F1"], [1, "#22D3EE"]],
                line=dict(width=0),
            ),
            text=list(yc.values), textposition="outside",
        ))
        fig.update_layout(
            title=dict(text="Papers by Year", font=dict(size=14, color="#F1F5F9"), x=0),
            xaxis=dict(showgrid=False, color="#475569"),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.04)", color="#475569"),
            **_PLOTLY_BASE,
        )
        st.plotly_chart(fig, use_container_width=True)

    with ch2:
        all_tags = [t for p in papers for t in p["tags"]]
        tc = pd.Series(all_tags).value_counts().head(10)
        fig = go.Figure(go.Pie(
            labels=tc.index, values=tc.values,
            hole=0.55,
            marker=dict(colors=["#6366F1","#22D3EE","#A78BFA","#10B981","#F59E0B","#EF4444","#EC4899","#8B5CF6","#14B8A6","#FB923C"]),
            textfont=dict(color="#fff"),
        ))
        fig.update_layout(
            title=dict(text="Top Research Topics", font=dict(size=14, color="#F1F5F9"), x=0),
            showlegend=True,
            legend=dict(font=dict(color="#94A3B8")),
            **_PLOTLY_BASE,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Timeline
    timeline = []
    for p in papers:
        if "added_at" in p:
            timeline.append({"date": p["added_at"], "type": "Paper Added", "title": p["title"]})
    for n in notes:
        if "created_at" in n:
            timeline.append({"date": n["created_at"], "type": "Note Created", "title": n["content"][:50] + "…"})

    if timeline:
        df_tl = pd.DataFrame(timeline)
        df_tl["date"] = pd.to_datetime(df_tl["date"])
        df_tl = df_tl.sort_values("date", ascending=False).head(25)
        fig = px.scatter(df_tl, x="date", y="type", color="type",
                         hover_data=["title"],
                         color_discrete_map={"Paper Added": "#6366F1", "Note Created": "#22D3EE"})
        fig.update_traces(marker=dict(size=12, opacity=0.85,
                                       line=dict(width=1.5, color="rgba(255,255,255,0.2)")))
        fig.update_layout(
            title=dict(text="Recent Activity Timeline", font=dict(size=14, color="#F1F5F9"), x=0),
            showlegend=True,
            legend=dict(font=dict(color="#94A3B8")),
            xaxis=dict(showgrid=False, color="#475569"),
            yaxis=dict(showgrid=False, color="#475569"),
            **_PLOTLY_BASE,
        )
        st.plotly_chart(fig, use_container_width=True)


# ─────────────────────────────────────────────
# VIEW: SETTINGS
# ─────────────────────────────────────────────
def show_settings():
    st.markdown("<div class='section-heading fade-up'>⚙️ Settings</div>", unsafe_allow_html=True)

    tabs = st.tabs(["👤 Profile", "🔑 API Configuration", "📤 Export Data", "ℹ️ About"])

    with tabs[0]:
        st.markdown("#### User Profile")
        st.text_input("Username", value="Researcher")
        st.text_input("Email", value="researcher@example.com")
        st.text_input("Institution", value="")
        st.text_area("Research Interests", height=100, placeholder="e.g. Machine learning, NLP, Computer Vision…")
        if st.button("Save Profile"):
            st.success("✅ Profile updated!")

    with tabs[1]:
        st.markdown("#### Letta Cloud API Configuration")
        st.markdown("<div class='glass-card' style='padding:1rem; color:#94A3B8; font-size:0.9rem;'>Enter your Letta Cloud credentials. Your API key is stored only in session memory and never persisted to disk.</div>", unsafe_allow_html=True)

        st.session_state.letta_api_key  = st.text_input("API Key (token)", value=st.session_state.letta_api_key, type="password")
        st.session_state.letta_project  = st.text_input("Project", value=st.session_state.letta_project or "default-project")
        st.session_state.letta_agent_id = st.text_input("Agent ID", value=st.session_state.letta_agent_id, placeholder="agent-xxxx-xxxx-xxxx-xxxx")
        st.session_state.letta_base_url = st.text_input("Custom Base URL (optional)", value=st.session_state.letta_base_url, placeholder="https://your-letta-endpoint")

        cA, cB = st.columns(2)
        with cA:
            if st.button("🔗 Save & Connect", use_container_width=True):
                try:
                    bind_cloud_client()
                    st.success("🎉 Connected to Letta Cloud successfully!")
                except Exception as e:
                    st.error(f"Connection failed: {e}")
        with cB:
            if st.button("🧪 Test Connection", use_container_width=True):
                with st.spinner("Testing…"):
                    result = letta_insights_cloud("Hello from ResearchPal 2.0.")
                    if "error" in result.lower() or "not configured" in result.lower():
                        st.error(result)
                    else:
                        st.success("✅ Connection successful!")
                        st.write(result)

    with tabs[2]:
        st.markdown("#### Export Your Research Data")
        db = st.session_state.research_db
        date_str = datetime.now().strftime("%Y%m%d")
        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                label="📄 Export Papers (JSON)",
                data=json.dumps(db.data["papers"], indent=2),
                file_name=f"researchpal_papers_{date_str}.json",
                mime="application/json",
                use_container_width=True,
            )
        with c2:
            st.download_button(
                label="📝 Export Notes (JSON)",
                data=json.dumps(db.data["notes"], indent=2),
                file_name=f"researchpal_notes_{date_str}.json",
                mime="application/json",
                use_container_width=True,
            )
        st.download_button(
            label="🗂️ Export All Data (JSON)",
            data=json.dumps(db.data, indent=2),
            file_name=f"researchpal_complete_{date_str}.json",
            mime="application/json",
            use_container_width=True,
        )

    with tabs[3]:
        st.markdown("""
        <div class='glass-card fade-up'>
          <div style='font-family:"Space Grotesk",sans-serif; font-size:1.3rem; font-weight:700; color:#F1F5F9; margin-bottom:1rem;'>🔬 About ResearchPal</div>
          <div style='display:flex; gap:0.5rem; margin-bottom:1.2rem; flex-wrap:wrap;'>
            <span class='tag'>v 2.0.0</span>
            <span class='tag'>Streamlit</span>
            <span class='tag'>Letta AI</span>
            <span class='tag'>arXiv API</span>
            <span class='tag'>MIT License</span>
          </div>
          <div style='color:#94A3B8; font-size:0.9rem; line-height:1.7;'>
            ResearchPal is your intelligent academic research co-pilot, helping you discover, organise, and synthesise knowledge at the speed of thought.<br><br>
            <strong style='color:#F1F5F9;'>Capabilities:</strong>
            <ul style='margin-top:0.5rem; padding-left:1.2rem;'>
              <li>Search and import papers from arXiv with live AI summaries</li>
              <li>Manage an annotated personal paper library</li>
              <li>Take contextual, tagged notes linked to papers</li>
              <li>Explore research topics with AI-generated insights from Letta</li>
              <li>Track your research activity with beautiful analytics charts</li>
            </ul>
          </div>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# VIEW: PAPER DETAIL MODAL
# ─────────────────────────────────────────────
def show_paper_details(paper):
    @st.dialog("Paper Details", width="large")
    def _modal():
        tags_html = "".join(f"<span class='tag'>{t}</span>" for t in paper["tags"])
        st.markdown(f"""
        <div style='margin-bottom:1rem;'>
          <div style='font-family:"Space Grotesk",sans-serif; font-size:1.25rem; font-weight:700; color:#F1F5F9; margin-bottom:0.5rem;'>{paper['title']}</div>
          <div style='color:#64748B; font-size:0.9rem;'>👤 {', '.join(paper['authors'])} &nbsp;·&nbsp; 📅 {paper['year']}</div>
          <div style='margin-top:0.8rem; display:flex; flex-wrap:wrap; gap:0.4rem;'>{tags_html}</div>
        </div>
        """, unsafe_allow_html=True)
        if paper.get("url"):
            st.link_button("📄 Open PDF / Source", paper["url"])
        st.markdown("---")
        st.markdown("**Abstract**")
        st.markdown(f"<div style='color:#94A3B8; font-size:0.9rem; line-height:1.7;'>{paper['abstract']}</div>", unsafe_allow_html=True)
        st.markdown("---")
        notes = st.session_state.research_db.get_paper_notes(paper.get("id"))
        st.markdown(f"**Notes ({len(notes)})**")
        for n in notes:
            st.markdown(f"<div class='note-card' style='margin-bottom:0.5rem;'>— {n['content']}</div>", unsafe_allow_html=True)
        new_note = st.text_area("Add a note")
        if st.button("💾 Save Note"):
            if new_note and paper.get("id"):
                st.session_state.research_db.add_note(paper["id"], new_note)
                st.success("Note added!")
                st.rerun()
    _modal()


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def main():
    render_header()
    selected = render_sidebar()

    views = {
        "Chat Assistant":  show_chat_interface,
        "Paper Library":   show_paper_library,
        "Research Notes":  show_research_notes,
        "Analytics":       show_analytics,
        "Settings":        show_settings,
    }
    views.get(selected, show_chat_interface)()


if __name__ == "__main__":
    main()
