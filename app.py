import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from ai_helpers import make_questions, score_interview
from avatar import (
    create_interviewer,
    get_conversation_text,
    get_minutes_left,
)
from auth_store import authenticate_user, create_account
from utils import clean_one_line, read_resume


# Set up the page and initialize every remembered key for this browser session.
st.set_page_config(page_title="AI Interviewer", layout="wide")

AUTH_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
body, div[data-testid="stAppViewContainer"], .stApp { background: #f8fbff !important; color: #111827; font-family: "DM Sans", Inter, Arial, sans-serif !important; }
div[data-testid="stAppViewContainer"] *:not([data-testid="stIconMaterial"]) {
    font-family: "DM Sans", Inter, Arial, sans-serif;
}
header[data-testid="stHeader"] { background: transparent; }
div[data-testid="stMainBlockContainer"] { max-width: 1080px !important; padding: 28px 24px 60px !important; }
.auth-top { display:flex; align-items:center; justify-content:space-between; margin-bottom:32px; }
.auth-brand { display:flex; align-items:center; gap:10px; color:#0f172a; font:800 17px Manrope,sans-serif !important; text-decoration:none; }
.auth-mark { display:grid; place-items:center; width:38px; height:38px; border-radius:12px; color:#fff; background:#2563eb; }
.auth-top a:last-child { color:#2563eb; font-size:13px; font-weight:700; text-decoration:none; }
.auth-aside { min-height:440px; padding:42px; border-radius:24px; color:#fff; background:linear-gradient(145deg,#0f172a,#1e3a8a); display:flex; flex-direction:column; justify-content:center; }
.auth-aside .auth-kicker { color:#bfdbfe; font-size:10px; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
.auth-aside h1 { margin:16px 0 12px; color:#fff; font:800 clamp(30px,4vw,44px)/1.15 Manrope,sans-serif !important; letter-spacing:-.04em; }
.auth-aside p { color:#dbeafe; font-size:14px; line-height:1.75; }
.auth-aside ul { display:grid; gap:12px; margin:20px 0 0; padding:0; list-style:none; color:#eff6ff; font-size:12px; }
.auth-aside li:before { content:"✓"; margin-right:10px; color:#93c5fd; font-weight:800; }
.auth-heading h2 { margin:0 0 5px; color:#0f172a; font:800 27px Manrope,sans-serif !important; letter-spacing:-.03em; }
.auth-heading p { margin:0 0 20px; color:#64748b; font-size:13px; line-height:1.6; }
div[data-testid="stForm"] { padding:24px; border:1px solid #e2e8f0; border-radius:18px; background:#fff; box-shadow:0 18px 45px #0f172a0b; }
div[data-testid="stTextInput"] label { color:#334155; font-size:12px; font-weight:700; }
div[data-testid="stTextInput"] input { min-height:44px; border-color:#cbd5e1; border-radius:9px; background:#fff; color:#111827; }
div[data-testid="stTextInput"] input:focus { border-color:#2563eb; box-shadow:0 0 0 2px #dbeafe; }
div[data-testid="stFormSubmitButton"] button, div[data-testid="stButton"] button[kind="primary"] {
    min-height:44px; border:0; border-radius:9px; color:#fff; background:#2563eb; font-weight:700;
}
div[data-testid="stFormSubmitButton"] button:hover, div[data-testid="stButton"] button[kind="primary"]:hover { background:#1d4ed8; }
div[data-testid="stLinkButton"] a { border-radius:9px; font-weight:700; }
.auth-footnote { margin-top:17px; color:#64748b; font-size:12px; text-align:center; }
.auth-footnote a { color:#2563eb; font-weight:700; text-decoration:none; }
.auth-privacy { margin-top:22px; color:#94a3b8; font-size:10px; line-height:1.6; }
@media (max-width:700px) {
    div[data-testid="stMainBlockContainer"] { padding:18px 14px 40px !important; }
    .auth-aside { min-height:auto; padding:25px; }
    .auth-aside h1 { font-size:30px; }
    div[data-testid="stForm"] { padding:18px; }
}
</style>
"""

DASHBOARD_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { color-scheme: light; }
body, div[data-testid="stAppViewContainer"], .stApp {
    background: #f7faff !important;
    color: #0f172a !important;
    font-family: "DM Sans", Inter, ui-sans-serif, system-ui, sans-serif !important;
}
div[data-testid="stAppViewContainer"] *:not([data-testid="stIconMaterial"]) {
    font-family: "DM Sans", Inter, ui-sans-serif, system-ui, sans-serif;
}
header[data-testid="stHeader"], div[data-testid="stSidebar"],
[data-testid="collapsedControl"] { display: none !important; }
div[data-testid="stMainBlockContainer"] {
    max-width: 1180px !important;
    padding: 18px 28px 64px !important;
}
h1, h2, h3, [data-testid="stMetricValue"] {
    color: #0f172a !important;
    font-family: Manrope, "DM Sans", sans-serif !important;
    letter-spacing: -.035em;
}
h1 { font-size: clamp(28px, 3vw, 38px) !important; font-weight: 800 !important; }
h2 { font-size: 25px !important; font-weight: 750 !important; }
p, label, [data-testid="stCaptionContainer"] {
    color: #475569;
}
div[data-testid="stHorizontalBlock"]:has(.dashboard-brand) {
    align-items: center;
    padding: 9px 0 17px;
    margin-bottom: 23px;
    border-bottom: 1px solid #e2e8f0;
}
.dashboard-brand {
    display: flex;
    align-items: center;
    gap: 11px;
    color: #0f172a;
    font: 800 17px Manrope, sans-serif !important;
    white-space: nowrap;
}
.dashboard-brand-mark {
    display: grid;
    place-items: center;
    width: 38px;
    height: 38px;
    border-radius: 12px;
    color: #fff;
    background: #2563eb;
    box-shadow: 0 5px 12px #2563eb30;
}
.dashboard-brand-mark svg { width: 21px; height: 21px; }
.dashboard-account-label {
    color: #94a3b8;
    font-size: 9px;
    font-weight: 800;
    letter-spacing: .12em;
    text-transform: uppercase;
}
div[data-testid="stCaptionContainer"] { font-size: 11px; }
div[data-testid="stButton"] button {
    min-height: 39px;
    padding: 0 15px;
    border: 1px solid #dbeafe;
    border-radius: 10px;
    color: #1d4ed8;
    background: #fff;
    font-size: 12px;
    font-weight: 700;
    transition: background .16s ease, border-color .16s ease, transform .16s ease;
}
div[data-testid="stButton"] button:hover {
    border-color: #93c5fd;
    color: #1d4ed8;
    background: #eff6ff;
    transform: translateY(-1px);
}
div[data-testid="stButton"] button[kind="primary"] {
    border-color: #2563eb;
    color: #fff;
    background: #2563eb;
}
div[data-testid="stButton"] button[kind="primary"]:hover {
    border-color: #1d4ed8;
    color: #fff;
    background: #1d4ed8;
}
.st-key-start_video_interview button,
.st-key-start_video_interview button * {
    color: #fff !important;
}
#dashboard-progress {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 0 0 28px;
    padding: 14px 18px;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    background: #fff;
    box-shadow: 0 7px 22px #0f172a08;
}
#dashboard-progress .progress-step {
    display: flex;
    align-items: center;
    gap: 9px;
    color: #94a3b8;
    font-size: 11px;
    font-weight: 700;
    white-space: nowrap;
}
#dashboard-progress .progress-number {
    display: grid;
    place-items: center;
    width: 26px;
    height: 26px;
    border: 1px solid #e2e8f0;
    border-radius: 50%;
    color: #64748b;
    background: #fff;
    font-size: 10px;
}
#dashboard-progress .progress-step.active { color: #1d4ed8; }
#dashboard-progress .progress-step.active .progress-number {
    border-color: #2563eb;
    color: #fff;
    background: #2563eb;
    box-shadow: 0 0 0 4px #dbeafe;
}
#dashboard-progress .progress-step.complete { color: #2563eb; }
#dashboard-progress .progress-step.complete .progress-number {
    border-color: #bfdbfe;
    color: #1d4ed8;
    background: #eff6ff;
}
#dashboard-progress .progress-line {
    height: 1px;
    flex: 1 1 25px;
    background: #e2e8f0;
}
div[data-testid="stChatMessage"] {
    gap: 13px;
    margin: 0 0 12px;
    padding: 15px 17px;
    border: 1px solid #e2e8f0;
    border-radius: 17px;
    background: #fff;
    box-shadow: 0 6px 20px #0f172a08;
}
div[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]
) {
    width: fit-content !important;
    max-width: min(78%, 760px) !important;
    margin-right: auto !important;
}
div[data-testid="stChatMessage"]:has(
    [data-testid="stChatMessageContent"][aria-label="Chat message from user"]
) {
    display: flex;
    flex-direction: row-reverse;
    width: fit-content !important;
    max-width: min(78%, 760px) !important;
    margin-left: auto !important;
    margin-right: 0 !important;
    border-color: #dbeafe;
    border-radius: 17px 17px 4px 17px;
    background: #eff6ff;
    text-align: right;
}
div[data-testid="stChatMessage"] [data-testid^="stChatMessageAvatar"] img {
    border: 1px solid #dbeafe;
    border-radius: 50%;
}
.chat-sender {
    margin-bottom: 4px;
    color: #1d4ed8;
    font-size: 11px;
    font-weight: 800;
}
.typing-indicator {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    color: #64748b;
    font-size: 12px;
    font-weight: 600;
}
.typing-dots { display: inline-flex; gap: 3px; }
.typing-dots i {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #60a5fa;
    animation: typing-pulse 1s infinite ease-in-out;
}
.typing-dots i:nth-child(2) { animation-delay: .15s; }
.typing-dots i:nth-child(3) { animation-delay: .3s; }
@keyframes typing-pulse {
    0%, 60%, 100% { opacity: .35; transform: translateY(0); }
    30% { opacity: 1; transform: translateY(-3px); }
}
div[data-testid="stChatInput"] {
    left: 0 !important;
    right: 0 !important;
    bottom: 14px !important;
    width: min(900px, calc(100vw - 40px)) !important;
    max-width: 900px !important;
    margin: 0 auto !important;
    padding: 8px 10px !important;
    box-sizing: border-box !important;
    border: 1px solid #dbeafe !important;
    border-radius: 14px !important;
    background: #fff !important;
    box-shadow: 0 12px 32px #1e3a8a12 !important;
}
div[data-testid="stChatInput"] textarea,
div[data-testid="stTextArea"] textarea,
div[data-testid="stTextInput"] input {
    border: 1px solid #cbd5e1;
    border-radius: 11px;
    color: #0f172a;
    background: #fff;
}
div[data-testid="stChatInput"] textarea:focus,
div[data-testid="stTextArea"] textarea:focus,
div[data-testid="stTextInput"] input:focus {
    border-color: #60a5fa;
    box-shadow: 0 0 0 3px #dbeafe;
}
div[data-testid="stFileUploaderDropzone"] {
    border: 1px dashed #93c5fd;
    border-radius: 14px;
    background: #f8fbff;
}
div[data-testid="stMetric"] {
    padding: 18px;
    border: 1px solid #e2e8f0;
    border-radius: 15px;
    background: #fff;
    box-shadow: 0 6px 20px #0f172a08;
}
div[data-testid="stExpander"] {
    border: 1px solid #e2e8f0;
    border-radius: 13px;
    background: #fff;
}
div[data-testid="stAlert"] { border-radius: 12px; }
hr { border-color: #e2e8f0 !important; }
@media (max-width: 700px) {
    div[data-testid="stMainBlockContainer"] { padding: 14px 14px 44px !important; }
    div[data-testid="stHorizontalBlock"]:has(.dashboard-brand) {
        padding-bottom: 12px;
        margin-bottom: 18px;
    }
    div[data-testid="stChatInput"] {
        width: calc(100vw - 24px) !important;
        max-width: calc(100vw - 24px) !important;
        bottom: 8px !important;
        padding: 6px !important;
    }
    #dashboard-progress { gap: 5px; padding: 11px 9px; }
    #dashboard-progress .progress-step { gap: 5px; font-size: 9px; }
    #dashboard-progress .progress-number { width: 22px; height: 22px; }
}
</style>
"""

ARUN_AVATAR_PATH = Path(__file__).with_name("arun-avatar.svg")

AUTH_INTRO = """
<div class="auth-aside">
  <div class="auth-kicker">AI Interviewer</div>
  <h1>Practice with purpose. Show up with confidence.</h1>
  <p>Prepare for your target role with questions based on your resume, then see practical feedback to guide your next step.</p>
  <ul><li>Three role- and resume-aware questions</li><li>Choose text practice or a video avatar</li><li>Get answer scores, resume fit, skill gaps, and a project idea</li></ul>
  <div class="auth-privacy">Your interview results stay in the current app session. Account credentials are stored separately as a salted password hash.</div>
</div>
"""

LANDING_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { color-scheme: light; }
html { scroll-behavior: smooth; }
body, div[data-testid="stAppViewContainer"], .stApp { background: #fff !important; }
header[data-testid="stHeader"] { display: none; }
div[data-testid="stMainBlockContainer"] {
    max-width: 100% !important;
    padding: 0 !important;
}
#ai-landing {
    --blue: #2563eb;
    --navy: #0f172a;
    --text: #111827;
    --muted: #64748b;
    --border: #e2e8f0;
    --pale: #eff6ff;
    color: var(--text);
    background: #fff;
    font-family: "DM Sans", Inter, ui-sans-serif, system-ui, sans-serif;
    font-size: 15px;
    line-height: 1.65;
    overflow-x: clip;
}
#ai-landing * { box-sizing: border-box; }
#ai-landing a { color: inherit; text-decoration: none; }
#ai-landing .wrap { width: min(1160px, calc(100% - 48px)); margin: 0 auto; }
#ai-landing .site-header {
    position: sticky; top: 0; z-index: 20; background: rgba(255,255,255,.96);
    border-bottom: 1px solid var(--border); backdrop-filter: blur(14px);
}
#ai-landing .nav {
    width: min(1240px, calc(100% - 48px)); min-height: 76px; margin: auto;
    display: flex; align-items: center; justify-content: space-between; gap: 30px;
}
#ai-landing .brand { display: inline-flex; align-items: center; gap: 11px; font: 800 17px Manrope, sans-serif; color: var(--navy); white-space: nowrap; }
#ai-landing .brand-mark {
    display: grid; place-items: center; width: 37px; height: 37px; border-radius: 12px;
    color: #fff; background: var(--blue); box-shadow: 0 5px 12px #2563eb30;
}
#ai-landing .brand-mark svg { width: 21px; height: 21px; }
#ai-landing .nav-links { display: flex; align-items: center; gap: 29px; color: #475569; font-size: 13px; font-weight: 600; }
#ai-landing .nav-links a, #ai-landing .footer-links a { transition: color .18s ease; }
#ai-landing .nav-links a:hover, #ai-landing .footer-links a:hover { color: var(--blue); }
#ai-landing .nav-actions { display: flex; align-items: center; gap: 13px; white-space: nowrap; }
#ai-landing .nav-login { color: #334155 !important; font-size: 12px; font-weight: 700; }
#ai-landing .nav-demo { padding: 8px 11px; border: 1px solid #bfdbfe; border-radius: 9px; color: #1d4ed8 !important; font-size: 11px; font-weight: 700; }
#ai-landing .nav-demo:hover { background: #eff6ff; }
#ai-landing .nav-cta, #ai-landing .button {
    display: inline-flex; align-items: center; justify-content: center; gap: 9px;
    min-height: 46px; padding: 0 20px; border: 1px solid transparent; border-radius: 10px;
    font-size: 13px; font-weight: 700; transition: transform .18s ease, box-shadow .18s ease, background .18s ease;
}
#ai-landing .nav-cta, #ai-landing .button-primary { background: var(--blue); color: #fff; box-shadow: 0 7px 16px #2563eb25; }
#ai-landing .nav-cta:hover, #ai-landing .button-primary:hover { background: #1d4ed8; transform: translateY(-2px); box-shadow: 0 10px 22px #2563eb35; }
#ai-landing .button-secondary { border-color: #bfdbfe; color: #1d4ed8; background: #fff; }
#ai-landing .button-secondary:hover { background: #eff6ff; transform: translateY(-2px); }
#ai-landing .mobile-nav { display: none; position: relative; }
#ai-landing .mobile-nav summary { list-style: none; cursor: pointer; color: var(--navy); font-size: 24px; }
#ai-landing .mobile-nav summary::-webkit-details-marker { display: none; }
#ai-landing .mobile-menu {
    position: absolute; right: 0; top: 43px; z-index: 30; width: 220px; padding: 12px;
    display: grid; gap: 4px; background: #fff; border: 1px solid var(--border);
    border-radius: 14px; box-shadow: 0 16px 40px #0f172a18;
}
#ai-landing .mobile-menu a { padding: 9px 10px; border-radius: 8px; color: #475569; font-size: 14px; }
#ai-landing .mobile-menu a:hover { color: var(--blue); background: var(--pale); }
#ai-landing section { scroll-margin-top: 85px; }
#ai-landing .hero {
    padding: 86px 0 75px;
    background: radial-gradient(ellipse at 86% 30%, #eff6ff 0, #fff 47%);
}
#ai-landing .hero-grid { display: grid; grid-template-columns: 1.02fr .98fr; align-items: center; gap: 65px; }
#ai-landing .eyebrow {
    display: inline-flex; align-items: center; gap: 8px; color: #1d4ed8;
    font-size: 11px; font-weight: 800; letter-spacing: .13em; text-transform: uppercase;
}
#ai-landing .eyebrow-dot { width: 7px; height: 7px; border-radius: 50%; background: #3b82f6; box-shadow: 0 0 0 4px #dbeafe; }
#ai-landing h1, #ai-landing h2, #ai-landing h3, #ai-landing p { margin-top: 0; }
#ai-landing h1 {
    max-width: 620px; margin: 18px 0 19px; color: var(--navy);
    font: 800 clamp(42px, 5vw, 66px)/1.08 Manrope, sans-serif; letter-spacing: -.055em;
}
#ai-landing h1 span { color: var(--blue); }
#ai-landing .hero-copy { max-width: 540px; margin-bottom: 28px; color: var(--muted); font-size: 16px; line-height: 1.8; }
#ai-landing .hero-actions { display: flex; flex-wrap: wrap; gap: 12px; }
#ai-landing .trust-row { display: flex; flex-wrap: wrap; gap: 18px; margin-top: 28px; color: #64748b; font-size: 11px; font-weight: 600; }
#ai-landing .trust-row span { display: inline-flex; align-items: center; gap: 7px; }
#ai-landing .check { color: #2563eb; font-size: 15px; font-weight: 800; }
#ai-landing .showcase { position: relative; min-width: 0; padding: 17px; border: 1px solid #dbeafe; border-radius: 24px; background: #f5f9ff; box-shadow: 0 24px 70px #1e3a8a12; }
#ai-landing .showcase-top { display: flex; justify-content: space-between; align-items: center; padding: 2px 3px 15px; color: #475569; font-size: 11px; font-weight: 700; }
#ai-landing .live { display: inline-flex; align-items: center; gap: 6px; color: #15803d; }
#ai-landing .live:before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: #22c55e; }
#ai-landing .preview-main { display: grid; grid-template-columns: 1.05fr .95fr; gap: 12px; }
#ai-landing .preview-video, #ai-landing .preview-score, #ai-landing .question-card, #ai-landing .feedback-card {
    border: 1px solid var(--border); border-radius: 15px; background: #fff;
}
#ai-landing .preview-video { min-height: 222px; padding: 13px; background: linear-gradient(160deg, #dbeafe, #eff6ff 60%, #fff); }
#ai-landing .video-toolbar { display: flex; align-items: center; justify-content: space-between; color: #64748b; font-size: 10px; font-weight: 700; }
#ai-landing .timer { padding: 4px 8px; border-radius: 7px; color: #1d4ed8; background: #fff; }
#ai-landing .avatar-visual { display: grid; place-items: center; width: 104px; height: 104px; margin: 19px auto 10px; border: 6px solid #ffffffa8; border-radius: 50%; color: #1d4ed8; background: linear-gradient(145deg, #bfdbfe, #fff); box-shadow: 0 12px 25px #1e40af18; }
#ai-landing .avatar-visual svg { width: 50px; height: 50px; }
#ai-landing .avatar-label { text-align: center; color: var(--navy); font-size: 11px; font-weight: 700; }
#ai-landing .avatar-sub { text-align: center; color: #64748b; font-size: 9px; }
#ai-landing .progress-label { display: flex; justify-content: space-between; margin: 13px 0 5px; color: #64748b; font-size: 9px; }
#ai-landing .progress, #ai-landing .mini-progress { overflow: hidden; height: 5px; border-radius: 8px; background: #e2e8f0; }
#ai-landing .progress span, #ai-landing .mini-progress span { display: block; height: 100%; border-radius: inherit; background: var(--blue); }
#ai-landing .question-card { margin-top: 12px; padding: 12px 14px; }
#ai-landing .card-kicker { color: #2563eb; font-size: 9px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; }
#ai-landing .question-card p { margin: 4px 0 0; color: #334155; font-size: 11px; font-weight: 600; line-height: 1.55; }
#ai-landing .preview-side { display: flex; flex-direction: column; gap: 12px; }
#ai-landing .preview-score { padding: 14px; }
#ai-landing .score-title { color: #64748b; font-size: 9px; font-weight: 700; }
#ai-landing .score-big { margin: 4px 0 2px; color: var(--navy); font: 800 29px Manrope, sans-serif; letter-spacing: -.05em; }
#ai-landing .score-big small { color: #94a3b8; font: 600 12px "DM Sans", sans-serif; letter-spacing: 0; }
#ai-landing .mini-row { display: flex; justify-content: space-between; margin-top: 10px; color: #64748b; font-size: 9px; }
#ai-landing .mini-row b { color: #334155; }
#ai-landing .mini-progress { height: 4px; margin-top: 4px; }
#ai-landing .feedback-card { padding: 12px; color: #475569; font-size: 10px; line-height: 1.5; }
#ai-landing .feedback-card strong { display: block; margin-bottom: 4px; color: var(--navy); font-size: 10px; }
#ai-landing .section { padding: 91px 0; }
#ai-landing .section-soft { background: #f8fbff; }
#ai-landing .section-heading { max-width: 720px; margin: 0 auto 43px; text-align: center; }
#ai-landing .section-heading h2 { margin: 10px 0 12px; color: var(--navy); font: 800 clamp(29px, 3.5vw, 42px)/1.2 Manrope, sans-serif; letter-spacing: -.04em; }
#ai-landing .section-heading p { max-width: 650px; margin: 0 auto; color: var(--muted); font-size: 15px; line-height: 1.75; }
#ai-landing .label { color: #2563eb; font-size: 10px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; }
#ai-landing .value-grid, #ai-landing .feature-grid, #ai-landing .benefit-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 17px; }
#ai-landing .detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 17px; }
#ai-landing .detail-card { padding: 26px; border: 1px solid var(--border); border-radius: 16px; background: #fff; }
#ai-landing .detail-card h3 { margin: 0 0 9px; color: var(--navy); font: 700 17px Manrope, sans-serif; }
#ai-landing .detail-card p { margin: 0; color: var(--muted); font-size: 13px; line-height: 1.75; }
#ai-landing .detail-list { display: grid; gap: 12px; margin: 16px 0 0; padding: 0; list-style: none; }
#ai-landing .detail-list li { position: relative; padding-left: 20px; color: #475569; font-size: 12px; line-height: 1.65; }
#ai-landing .detail-list li:before { position: absolute; left: 0; content: "✓"; color: var(--blue); font-weight: 800; }
#ai-landing .tech-tags { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 16px; }
#ai-landing .tech-tags span { padding: 6px 9px; border: 1px solid #dbeafe; border-radius: 8px; color: #1d4ed8; background: #f8fbff; font-size: 10px; font-weight: 700; }
#ai-landing .info-card, #ai-landing .feature-card, #ai-landing .benefit-card {
    padding: 25px; border: 1px solid var(--border); border-radius: 16px; background: #fff;
    transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
}
#ai-landing .info-card:hover, #ai-landing .feature-card:hover, #ai-landing .benefit-card:hover { transform: translateY(-4px); border-color: #bfdbfe; box-shadow: 0 15px 32px #0f172a0b; }
#ai-landing .number { display: block; margin-bottom: 15px; color: #2563eb; font: 800 12px Manrope, sans-serif; letter-spacing: .08em; }
#ai-landing .icon-box { display: grid; place-items: center; width: 42px; height: 42px; margin-bottom: 17px; border-radius: 12px; color: #1d4ed8; background: #eff6ff; font-size: 19px; font-weight: 700; }
#ai-landing .info-card h3, #ai-landing .feature-card h3, #ai-landing .benefit-card h3 { margin: 0 0 8px; color: var(--navy); font: 700 16px/1.35 Manrope, sans-serif; }
#ai-landing .info-card p, #ai-landing .feature-card p, #ai-landing .benefit-card p { margin: 0; color: var(--muted); font-size: 13px; line-height: 1.75; }
#ai-landing .feature-grid { grid-template-columns: repeat(3, 1fr); }
#ai-landing .steps { position: relative; display: grid; grid-template-columns: repeat(5, 1fr); gap: 17px; }
#ai-landing .steps:before { position: absolute; top: 23px; left: 8%; right: 8%; height: 1px; content: ""; background: #bfdbfe; }
#ai-landing .step { position: relative; z-index: 1; padding: 0 5px; }
#ai-landing .step-number { display: grid; place-items: center; width: 46px; height: 46px; margin-bottom: 20px; border: 5px solid #eff6ff; border-radius: 50%; color: #fff; background: var(--blue); font: 800 10px Manrope, sans-serif; box-shadow: 0 0 0 1px #bfdbfe; }
#ai-landing .step h3 { margin: 0 0 8px; color: var(--navy); font: 700 14px Manrope, sans-serif; }
#ai-landing .step p { margin: 0; color: var(--muted); font-size: 12px; line-height: 1.7; }
#ai-landing .mode-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
#ai-landing .mode-card { padding: 27px; border: 1px solid var(--border); border-radius: 19px; background: #fff; box-shadow: 0 12px 36px #0f172a08; }
#ai-landing .mode-card h3 { margin: 0 0 8px; color: var(--navy); font: 700 21px Manrope, sans-serif; }
#ai-landing .mode-card > p { min-height: 54px; margin: 0 0 18px; color: var(--muted); font-size: 13px; line-height: 1.7; }
#ai-landing .mode-preview { display: flex; align-items: center; gap: 13px; min-height: 118px; margin: 17px 0; padding: 16px; border: 1px solid #dbeafe; border-radius: 14px; background: #f8fbff; }
#ai-landing .mode-avatar { display: grid; flex: 0 0 54px; place-items: center; width: 54px; height: 54px; border-radius: 50%; color: #1d4ed8; background: #dbeafe; font-size: 20px; }
#ai-landing .mode-lines { flex: 1; }
#ai-landing .mode-lines b { display: block; color: #334155; font-size: 11px; }
#ai-landing .mode-lines span { display: block; margin-top: 5px; color: #64748b; font-size: 10px; }
#ai-landing .mode-status { color: #2563eb; font-size: 10px; font-weight: 700; white-space: nowrap; }
#ai-landing .chat-preview { display: grid; flex: 1; gap: 7px; }
#ai-landing .bubble { width: fit-content; max-width: 92%; padding: 7px 10px; border-radius: 10px; color: #475569; background: #fff; font-size: 10px; }
#ai-landing .bubble.user { justify-self: end; color: #1d4ed8; background: #dbeafe; }
#ai-landing .result-grid { display: grid; grid-template-columns: .86fr 1.14fr; align-items: center; gap: 65px; }
#ai-landing .result-copy h2 { margin: 10px 0 13px; color: var(--navy); font: 800 clamp(30px, 3.5vw, 43px)/1.2 Manrope, sans-serif; letter-spacing: -.04em; }
#ai-landing .result-copy > p { margin-bottom: 25px; color: var(--muted); font-size: 14px; line-height: 1.75; }
#ai-landing .result-item { display: grid; grid-template-columns: 28px 1fr; gap: 12px; margin-top: 17px; }
#ai-landing .result-item .check { display: grid; place-items: center; width: 25px; height: 25px; border-radius: 8px; background: #eff6ff; font-size: 12px; }
#ai-landing .result-item strong { display: block; color: var(--navy); font-size: 13px; }
#ai-landing .result-item span { display: block; color: var(--muted); font-size: 11px; line-height: 1.55; }
#ai-landing .scorecard { padding: 23px; border: 1px solid var(--border); border-radius: 20px; background: #fff; box-shadow: 0 22px 65px #0f172a12; }
#ai-landing .scorecard-head { display: flex; align-items: center; justify-content: space-between; padding-bottom: 17px; border-bottom: 1px solid #eef2f7; }
#ai-landing .scorecard-head strong { color: var(--navy); font: 700 14px Manrope, sans-serif; }
#ai-landing .sample-badge { padding: 4px 8px; border-radius: 20px; color: #1d4ed8; background: #eff6ff; font-size: 9px; font-weight: 700; }
#ai-landing .scorecard-summary { display: flex; align-items: center; gap: 18px; padding: 18px 0; }
#ai-landing .score-circle { display: grid; place-content: center; flex: 0 0 76px; width: 76px; height: 76px; border: 7px solid #dbeafe; border-right-color: var(--blue); border-radius: 50%; color: var(--navy); text-align: center; font: 800 20px Manrope, sans-serif; }
#ai-landing .score-circle small { color: #64748b; font: 600 8px "DM Sans", sans-serif; }
#ai-landing .scorecard-summary strong { display: block; color: var(--navy); font-size: 13px; }
#ai-landing .scorecard-summary span { display: block; color: var(--muted); font-size: 10px; }
#ai-landing .score-metrics { display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; }
#ai-landing .metric-tile { padding: 10px; border: 1px solid #eef2f7; border-radius: 10px; }
#ai-landing .metric-tile span { display: block; color: #64748b; font-size: 9px; }
#ai-landing .metric-tile b { color: var(--navy); font-size: 12px; }
#ai-landing .sample-feedback { margin-top: 12px; padding: 13px; border-radius: 11px; color: #475569; background: #f8fbff; font-size: 10px; line-height: 1.6; }
#ai-landing .sample-feedback strong { display: block; margin-bottom: 3px; color: var(--navy); }
#ai-landing .skills-row { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
#ai-landing .skills-row span { padding: 4px 8px; border-radius: 20px; color: #1d4ed8; background: #eff6ff; font-size: 9px; }
#ai-landing .benefit-grid { grid-template-columns: repeat(4, 1fr); }
#ai-landing .benefit-card { padding: 22px; }
#ai-landing .cta-panel { padding: 58px 25px; border-radius: 24px; color: #fff; background: var(--navy); text-align: center; }
#ai-landing .cta-panel h2 { max-width: 700px; margin: 0 auto 13px; font: 800 clamp(30px, 4vw, 44px)/1.2 Manrope, sans-serif; letter-spacing: -.04em; }
#ai-landing .cta-panel p { max-width: 640px; margin: 0 auto 23px; color: #cbd5e1; font-size: 14px; line-height: 1.75; }
#ai-landing .cta-panel .button { margin: 0 6px 8px; color: #1d4ed8; background: #fff; }
#ai-landing .cta-panel .button:hover { background: #eff6ff; transform: translateY(-2px); }
#ai-landing .cta-note { display: block; margin-top: 13px; color: #cbd5e1; font-size: 11px; }
#ai-landing .faq-list { max-width: 790px; margin: auto; border-top: 1px solid var(--border); }
#ai-landing .faq-list details { border-bottom: 1px solid var(--border); }
#ai-landing .faq-list summary { position: relative; padding: 19px 35px 19px 0; cursor: pointer; color: var(--navy); font-size: 14px; font-weight: 700; list-style: none; }
#ai-landing .faq-list summary::-webkit-details-marker { display: none; }
#ai-landing .faq-list summary:after { position: absolute; right: 4px; content: "+"; color: var(--blue); font-size: 21px; font-weight: 400; transition: transform .2s ease; }
#ai-landing .faq-list details[open] summary:after { content: "−"; }
#ai-landing .faq-answer { max-width: 700px; padding: 0 35px 18px 0; color: var(--muted); font-size: 13px; line-height: 1.75; animation: faq-in .2s ease both; }
@keyframes faq-in { from { opacity: 0; transform: translateY(-4px); } to { opacity: 1; transform: translateY(0); } }
#ai-landing .footer { padding: 42px 0 24px; border-top: 1px solid var(--border); background: #fbfdff; }
#ai-landing .footer-top { display: grid; grid-template-columns: 1.4fr 1fr 1fr; gap: 35px; padding-bottom: 30px; }
#ai-landing .footer-brand p { max-width: 270px; margin: 12px 0 0; color: var(--muted); font-size: 12px; }
#ai-landing .footer h4 { margin: 0 0 12px; color: var(--navy); font-size: 12px; }
#ai-landing .footer-links { display: grid; justify-items: start; gap: 7px; color: var(--muted); font-size: 12px; }
#ai-landing .copyright { padding-top: 17px; border-top: 1px solid var(--border); color: #94a3b8; font-size: 10px; text-align: center; }
@supports (animation-timeline: view()) {
    #ai-landing .reveal { animation: reveal-in linear both; animation-timeline: view(); animation-range: entry 0% entry 30%; }
}
@keyframes reveal-in { from { opacity: .25; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
@media (max-width: 900px) {
    #ai-landing .nav-links { gap: 16px; }
    #ai-landing .hero-grid { gap: 32px; }
    #ai-landing .result-grid { gap: 35px; }
    #ai-landing .steps { grid-template-columns: repeat(5, 1fr); gap: 10px; }
}
@media (max-width: 700px) {
    #ai-landing .wrap, #ai-landing .nav { width: min(100% - 34px, 560px); }
    #ai-landing .nav { min-height: 66px; }
    #ai-landing .nav-links, #ai-landing .nav-actions { display: none; }
    #ai-landing .mobile-nav { display: block; }
    #ai-landing .hero { padding: 58px 0 53px; }
    #ai-landing .hero-grid, #ai-landing .result-grid { grid-template-columns: 1fr; gap: 36px; }
    #ai-landing h1 { font-size: clamp(40px, 12vw, 54px); }
    #ai-landing .hero-copy { font-size: 14px; }
    #ai-landing .showcase { padding: 12px; }
    #ai-landing .section { padding: 67px 0; }
    #ai-landing .section-heading { margin-bottom: 31px; }
    #ai-landing .value-grid, #ai-landing .feature-grid, #ai-landing .detail-grid, #ai-landing .mode-grid { grid-template-columns: 1fr; }
    #ai-landing .benefit-grid { grid-template-columns: repeat(2, 1fr); }
    #ai-landing .steps { grid-template-columns: 1fr; gap: 18px; }
    #ai-landing .steps:before { top: 22px; bottom: 20px; left: 22px; right: auto; width: 1px; height: auto; }
    #ai-landing .step { display: grid; grid-template-columns: 46px 1fr; column-gap: 14px; padding: 0; }
    #ai-landing .step-number { grid-row: span 2; margin: 0; }
    #ai-landing .step h3 { align-self: end; }
    #ai-landing .step p { align-self: start; }
    #ai-landing .mode-card > p { min-height: auto; }
    #ai-landing .footer-top { grid-template-columns: 1fr 1fr; }
    #ai-landing .footer-brand { grid-column: 1 / -1; }
}
@media (max-width: 420px) {
    #ai-landing .wrap, #ai-landing .nav { width: calc(100% - 28px); }
    #ai-landing .preview-main { grid-template-columns: 1fr; }
    #ai-landing .preview-side { display: grid; grid-template-columns: 1fr 1fr; }
    #ai-landing .feedback-card { align-self: stretch; }
    #ai-landing .benefit-grid { grid-template-columns: 1fr; }
    #ai-landing .hero-actions { display: grid; }
    #ai-landing .hero-actions .button { width: 100%; }
    #ai-landing .trust-row { gap: 9px 14px; }
    #ai-landing .scorecard { padding: 16px; }
    #ai-landing .score-metrics { gap: 5px; }
    #ai-landing .metric-tile { padding: 8px 6px; }
}
@media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    #ai-landing *, #ai-landing *:before, #ai-landing *:after {
        animation-duration: .01ms !important; animation-iteration-count: 1 !important;
        transition-duration: .01ms !important; scroll-behavior: auto !important;
    }
}
</style>
"""

LANDING_CONTENT = """
<div id="ai-landing">
  <header class="site-header">
    <nav class="nav" aria-label="Main navigation">
      <a class="brand" href="#home" aria-label="AI Interviewer home">
        <span class="brand-mark"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="8" y="3" width="8" height="13" rx="4"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3m-4 0h8"/></svg></span>
        <span>AI Interviewer</span>
      </a>
      <div class="nav-links">
        <a href="#home">Home</a><a href="#project-details">About</a><a href="#features">Features</a><a href="#how-it-works">How It Works</a><a href="#benefits">Benefits</a><a href="#faq">FAQ</a>
      </div>
      <div class="nav-actions"><a class="nav-login" href="?view=login">Log in</a><a class="nav-demo" href="?view=demo">Try Demo</a><a class="nav-cta" href="?view=signup">Create account <span aria-hidden="true">→</span></a></div>
      <details class="mobile-nav">
        <summary aria-label="Open navigation menu">☰</summary>
        <div class="mobile-menu">
          <a href="#home">Home</a><a href="#project-details">About the Project</a><a href="#features">Features</a><a href="#how-it-works">How It Works</a><a href="#benefits">Benefits</a><a href="#faq">FAQ</a><a href="?view=login">Log in</a><a href="?view=signup">Create account</a><a href="?view=demo">Try Demo →</a>
        </div>
      </details>
    </nav>
  </header>

  <main>
    <section class="hero" id="home">
      <div class="wrap hero-grid">
        <div class="reveal">
          <div class="eyebrow"><span class="eyebrow-dot"></span> AI-powered interview preparation</div>
          <h1>Your Next Interview.<br>Your <span>Best Performance.</span></h1>
          <p class="hero-copy">Upload a readable PDF resume, choose a target role, and get three tailored interview questions. Practice by text or with a video avatar, then review your answer scores, resume fit, skill gaps, and a project idea.</p>
          <div class="hero-actions">
            <a class="button button-primary" href="?view=signup">Start Free Interview <span aria-hidden="true">→</span></a>
            <a class="button button-secondary" href="#features">Explore Features</a>
            <a class="button button-secondary" href="?view=demo">Try Demo</a>
          </div>
          <div class="trust-row"><span><b class="check">✓</b> 3 Resume-Based Questions</span><span><b class="check">✓</b> Video &amp; Text Modes</span><span><b class="check">✓</b> No Login Required</span></div>
        </div>
        <div class="showcase reveal" aria-label="Illustrative interview and scorecard preview">
          <div class="showcase-top"><span>Interview practice</span><span class="live">Session ready</span></div>
          <div class="preview-main">
            <div>
              <div class="preview-video">
                <div class="video-toolbar"><span>AI INTERVIEWER</span><span class="timer">02:00 MAX</span></div>
                <div class="avatar-visual"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="24" cy="17" r="8"/><path d="M9 42c1-8 7-13 15-13s14 5 15 13M20 17h.1M28 17h.1"/></svg></div>
                <div class="avatar-label">Your AI Interviewer</div><div class="avatar-sub">Listening to your response</div>
                <div class="progress-label"><span>Question 2 of 3</span><span>67%</span></div><div class="progress"><span style="width:67%"></span></div>
              </div>
              <div class="question-card"><div class="card-kicker">Current question</div><p>Tell me about a project where you solved a challenging problem.</p></div>
            </div>
            <div class="preview-side">
              <div class="preview-score">
                <div class="score-title">ILLUSTRATIVE SAMPLE SCORE</div><div class="score-big">82 <small>/ 100</small></div>
                <div class="mini-row"><span>Resume fit</span><b>65%</b></div><div class="mini-progress"><span style="width:65%"></span></div>
                <div class="mini-row"><span>Question 1</span><b>8 / 10</b></div><div class="mini-progress"><span style="width:80%"></span></div>
              </div>
              <div class="feedback-card"><strong>Feedback preview</strong>Make your example stronger by explaining the measurable result of your work.</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="value">
      <div class="wrap">
        <div class="section-heading reveal"><div class="label">The product at a glance</div><h2>Interview Practice Built Around Your Resume</h2><p>AI Interviewer is a small, session-based practice app for students and job seekers. It turns a target role and a readable resume into a short interview and practical next steps.</p></div>
        <div class="value-grid">
          <article class="info-card reveal"><span class="number">01</span><h3>Three Tailored Questions</h3><p>The role and resume guide the questions: one about the role, then two about projects, experience, or skills found in the resume.</p></article>
          <article class="info-card reveal"><span class="number">02</span><h3>Choose How to Practice</h3><p>Answer the same three questions in text mode, or speak with the Awais video avatar when free minutes are available.</p></article>
          <article class="info-card reveal"><span class="number">03</span><h3>Useful Next Steps</h3><p>Review an overall interview score, resume-fit percentage, feedback for each answer, missing skills, and one suggested project.</p></article>
        </div>
      </div>
    </section>

    <section class="section section-soft" id="features">
      <div class="wrap">
        <div class="section-heading reveal"><div class="label">Powerful features</div><h2>More Than Just an Interview Simulator</h2><p>An intelligent interview preparation experience designed to help you identify your strengths and improve your weaknesses.</p></div>
        <div class="feature-grid">
          <article class="feature-card reveal"><div class="icon-box" aria-hidden="true">⌕</div><h3>PDF Resume Reading</h3><p>Reads selectable text from a PDF resume up to 5 MB. Scanned image-only resumes need text recognition and are not supported.</p></article>
          <article class="feature-card reveal"><div class="icon-box" aria-hidden="true">↗</div><h3>Role-Based Questions</h3><p>Creates exactly three short questions: one role question and two grounded in the candidate's resume.</p></article>
          <article class="feature-card reveal"><div class="icon-box" aria-hidden="true">◉</div><h3>Video Interview Mode</h3><p>Uses the Beyond Presence Awais avatar, asks one question at a time, and has a two-minute session limit.</p></article>
          <article class="feature-card reveal"><div class="icon-box" aria-hidden="true">▤</div><h3>Text Interview Mode</h3><p>Answer the same three questions in text. This remains available when video minutes are low or video is unavailable.</p></article>
          <article class="feature-card reveal"><div class="icon-box" aria-hidden="true">✓</div><h3>Answer-by-Answer Scoring</h3><p>Each answer gets a 0–10 score, a short summary, and up to three points that were missing.</p></article>
          <article class="feature-card reveal"><div class="icon-box" aria-hidden="true">◎</div><h3>Resume Fit &amp; Skill Gaps</h3><p>See a resume-fit percentage, three to five missing skills, and one practical project idea for your resume.</p></article>
        </div>
      </div>
    </section>

    <section class="section" id="how-it-works">
      <div class="wrap">
        <div class="section-heading reveal"><div class="label">Your interview journey</div><h2>From Resume Upload to Interview Insights in 5 Simple Steps</h2><p>A clear, focused flow from getting ready to understanding what to improve.</p></div>
        <div class="steps">
          <article class="step reveal"><span class="step-number">01</span><h3>Enter Your Details</h3><p>Enter your name and select the job role you want to prepare for.</p></article>
          <article class="step reveal"><span class="step-number">02</span><h3>Upload Your Resume</h3><p>Upload your PDF so the AI can understand your professional background.</p></article>
          <article class="step reveal"><span class="step-number">03</span><h3>Choose Your Mode</h3><p>Select your preferred experience: video interview or text interview.</p></article>
          <article class="step reveal"><span class="step-number">04</span><h3>Complete Your Interview</h3><p>Answer all three role- and resume-based questions by text or video. Video is limited to two minutes.</p></article>
          <article class="step reveal"><span class="step-number">05</span><h3>Get Your Report</h3><p>Review your score, resume fit, answer summaries, missing points, missing skills, and recommended project.</p></article>
        </div>
      </div>
    </section>

    <section class="section section-soft" id="project-details">
      <div class="wrap">
        <div class="section-heading reveal"><div class="label">About this project</div><h2>What Happens Behind the Interview</h2><p>A transparent overview of the app's AI services, how results are produced, and what happens to your information.</p></div>
        <div class="detail-grid">
          <article class="detail-card reveal"><h3>How the AI works</h3><p>The app extracts resume text, then sends the role and resume to Groq to generate the questions. After practice, Groq evaluates the answers and resume against the selected role.</p><ul class="detail-list"><li>Exactly three generated questions, checked and retried once if the response is unusable.</li><li>Answers are scored from 0 to 10 using a content-focused rubric; unanswered questions receive zero.</li><li>The scoring guidance focuses on answer content, not accent, grammar, filler words, or confidence.</li><li>Python calculates the final interview score from the three answer scores.</li><li>The scorecard includes resume fit, missing skills, and a one-student project idea.</li></ul></article>
          <article class="detail-card reveal"><h3>Technology used</h3><p>The interface and session flow run in Python and Streamlit. External services handle language generation and the live avatar experience.</p><div class="tech-tags"><span>Python 3.10+</span><span>Streamlit</span><span>Groq AI</span><span>openai/gpt-oss-120b</span><span>Beyond Presence</span><span>pypdf</span><span>SQLite</span><span>requests</span></div><ul class="detail-list"><li>python-dotenv reads local API keys from the .env file; Streamlit secrets can be used for deployment.</li><li>pypdf extracts text from the uploaded PDF in memory; SQLite stores account names, emails, and password hashes locally.</li></ul></article>
          <article class="detail-card reveal"><h3>Privacy and session storage</h3><p>Account records are kept in a local SQLite file; interview content is still temporary and is not saved with the account.</p><ul class="detail-list"><li>SQLite stores the full name, normalized email, and a salted password hash, never the plain-text password.</li><li>Resume text is sent to Groq for question generation and scoring; video conversation and transcript use Beyond Presence.</li><li>The app keeps interview information in Streamlit session memory, not in the account database or a local resume file.</li><li>Refreshing or closing the browser tab clears the interview session and its results.</li><li>Keep API keys in .env or deployment secrets, never in source code.</li></ul></article>
          <article class="detail-card reveal"><h3>Limits and honest expectations</h3><p>AI Interviewer is a practice aid, not a hiring decision or a promise of employment.</p><ul class="detail-list"><li>Upload a text-readable PDF up to 5 MB; scanned image-only PDFs are not supported.</li><li>There are three questions per practice session, and video sessions last at most two minutes.</li><li>Video use depends on Beyond Presence availability and remaining free minutes; text mode is the alternative.</li><li>Accounts are local to this installation. Email verification and password-reset email are not configured.</li><li>There are no payments, saved interview history, downloads, video recording, or multiple languages.</li><li>The scorecard is AI-generated feedback and should be treated as guidance, not an objective hiring result.</li></ul></article>
        </div>
      </div>
    </section>

    <section class="section section-soft" id="modes">
      <div class="wrap">
        <div class="section-heading reveal"><div class="label">Two ways to practice</div><h2>Practice Your Way. Perform Your Best.</h2><p>Choose the interview experience that matches your preparation style.</p></div>
        <div class="mode-grid">
          <article class="mode-card reveal"><div class="icon-box" aria-hidden="true">◉</div><h3>Video Interview</h3><p>Experience an interactive interview simulation with an AI interviewer. Build confidence in a realistic interview environment.</p><div class="mode-preview"><div class="mode-avatar" aria-hidden="true">AI</div><div class="mode-lines"><b>AI Interviewer</b><span>Tell me about a project you are proud of.</span></div><span class="mode-status">● Mic ready</span></div><a class="button button-primary" href="?view=signup">Try Video Interview <span aria-hidden="true">→</span></a></article>
          <article class="mode-card reveal"><div class="icon-box" aria-hidden="true">▤</div><h3>Text Interview</h3><p>Practice through a clean text-based experience. Focus on structuring your thoughts and improving your responses.</p><div class="mode-preview"><div class="chat-preview"><div class="bubble">What interests you about this role?</div><div class="bubble user">I enjoy solving practical problems with data.</div><div class="progress"><span style="width:40%"></span></div></div><span class="mode-status">Question 2 of 3</span></div><a class="button button-secondary" href="?view=signup">Try Text Interview <span aria-hidden="true">→</span></a></article>
        </div>
      </div>
    </section>

    <section class="section" id="results">
      <div class="wrap result-grid">
        <div class="result-copy reveal"><div class="label">Your performance, decoded</div><h2>Know Where You Stand. Discover How to Improve.</h2><p>Go beyond simply answering questions. Understand your performance with personalized AI-generated insights.</p>
          <div class="result-item"><b class="check">✓</b><div><strong>Interview Performance Score</strong><span>Understand your overall interview performance through an AI-generated score.</span></div></div>
          <div class="result-item"><b class="check">✓</b><div><strong>Answer-by-Answer Feedback</strong><span>See what you answered well and what you could improve for every question.</span></div></div>
          <div class="result-item"><b class="check">✓</b><div><strong>Missing Skills Identification</strong><span>Identify role-relevant skills that are not shown on your resume.</span></div></div>
          <div class="result-item"><b class="check">✓</b><div><strong>Recommended Next Project</strong><span>Explore a practical project idea to help address skill gaps.</span></div></div>
        </div>
        <div class="scorecard reveal" aria-label="Illustrative sample scorecard, not actual user results">
          <div class="scorecard-head"><strong>Interview scorecard</strong><span class="sample-badge">Illustrative sample</span></div>
          <div class="scorecard-summary"><div class="score-circle">82<small>OUT OF 100</small></div><div><strong>Strong foundation</strong><span>Sample performance snapshot</span></div></div>
          <div class="score-metrics"><div class="metric-tile"><span>Resume fit</span><b>65%</b></div><div class="metric-tile"><span>Question 1</span><b>8 / 10</b></div><div class="metric-tile"><span>Question 2</span><b>7 / 10</b></div></div>
          <div class="sample-feedback"><strong>Sample feedback</strong>Use one specific example to make your answer more memorable.</div>
          <div class="sample-feedback"><strong>Skills to explore</strong><div class="skills-row"><span>SQL</span><span>Deployment</span><span>Testing</span></div></div>
          <div class="sample-feedback"><strong>Project idea</strong>Build a small data dashboard that turns a public dataset into useful insights.</div>
        </div>
      </div>
    </section>

    <section class="section section-soft" id="benefits">
      <div class="wrap">
        <div class="section-heading reveal"><div class="label">Why AI Interviewer?</div><h2>Don't Just Prepare for Interviews. Prepare to Succeed.</h2><p>Make every practice session useful, focused, and connected to your goals.</p></div>
        <div class="benefit-grid">
          <article class="benefit-card reveal"><div class="icon-box" aria-hidden="true">✦</div><h3>Personalized Preparation</h3><p>Questions and feedback reflect your selected role and uploaded resume.</p></article>
          <article class="benefit-card reveal"><div class="icon-box" aria-hidden="true">◷</div><h3>Save Preparation Time</h3><p>Complete a focused interview simulation in just a few minutes.</p></article>
          <article class="benefit-card reveal"><div class="icon-box" aria-hidden="true">⌖</div><h3>Understand Your Weaknesses</h3><p>Get clear feedback to see where you can improve your answers.</p></article>
          <article class="benefit-card reveal"><div class="icon-box" aria-hidden="true">↗</div><h3>Build a Stronger Portfolio</h3><p>Find skill gaps and get a relevant project recommendation.</p></article>
        </div>
      </div>
    </section>

    <section class="section" id="get-started">
      <div class="wrap"><div class="cta-panel reveal"><h2>Your Next Opportunity Starts With One Interview.</h2><p>Take the first step toward your dream role. Practice with AI, understand your strengths, and become a more confident candidate.</p><a class="button" href="?view=signup">Create your account <span aria-hidden="true">→</span></a><a class="button button-demo" href="?view=demo">Try Demo</a><span class="cta-note">Five minutes. Personalized feedback. A smarter way to prepare.</span></div></div>
    </section>

    <section class="section section-soft" id="faq">
      <div class="wrap"><div class="section-heading reveal"><div class="label">FAQ</div><h2>Frequently Asked Questions</h2><p>Helpful details before your first practice interview.</p></div>
        <div class="faq-list">
          <details name="faq"><summary>What is AI Interviewer?</summary><div class="faq-answer">AI Interviewer is an AI-powered interview preparation platform that lets candidates practice based on their resumes and selected job roles.</div></details>
          <details name="faq"><summary>How long does an interview take?</summary><div class="faq-answer">The experience is designed around a focused practice session. Video interviews have a two-minute maximum; the whole preparation flow may take about five minutes.</div></details>
          <details name="faq"><summary>Can I choose between video and text interviews?</summary><div class="faq-answer">Yes. You can select video interview mode or text interview mode after your role-based questions are prepared.</div></details>
          <details name="faq"><summary>Do I need to upload my resume?</summary><div class="faq-answer">Yes. Uploading a text-readable PDF helps the AI understand your skills and professional background and personalize your interview.</div></details>
          <details name="faq"><summary>What will I receive after completing an interview?</summary><div class="faq-answer">You receive an overall interview score, feedback on individual answers, missing skill recommendations, and one suggested project.</div></details>
          <details name="faq"><summary>Can I try the app without creating an account?</summary><div class="faq-answer">Yes. Choose Try Demo on this page or the login page to enter the same interview flow as a guest.</div></details>
          <details name="faq"><summary>Where is my account stored?</summary><div class="faq-answer">Accounts are stored in a local SQLite file on this app installation. The app stores your email and a salted password hash, not your plain-text password. Accounts do not sync between installations.</div></details>
          <details name="faq"><summary>Does AI Interviewer guarantee a job?</summary><div class="faq-answer">No. AI Interviewer is a preparation tool designed to help you practice, identify areas to improve, and build confidence. It does not guarantee employment.</div></details>
        </div>
      </div>
    </section>
  </main>

  <footer class="footer"><div class="wrap">
    <div class="footer-top">
      <div class="footer-brand"><a class="brand" href="#home"><span class="brand-mark"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="8" y="3" width="8" height="13" rx="4"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3m-4 0h8"/></svg></span><span>AI Interviewer</span></a><p>Practice smarter. Improve faster. Interview with confidence.</p></div>
      <div><h4>Explore</h4><div class="footer-links"><a href="#home">Home</a><a href="#project-details">About the Project</a><a href="#features">Features</a><a href="#how-it-works">How It Works</a><a href="#faq">FAQ</a></div></div>
      <div><h4>Get started</h4><div class="footer-links"><a href="?view=signup">Create an account</a><a href="?view=login">Log in</a><a href="?view=demo">Try Demo</a></div></div>
    </div>
    <div class="copyright">© 2026 AI Interviewer. All rights reserved.</div>
  </div></footer>
</div>
"""


# Render the public landing page and link its calls to action into the interview flow.
def show_landing_page():
    st.markdown(LANDING_STYLE, unsafe_allow_html=True)
    # Keep the whole HTML document in one Markdown HTML block.
    landing_html = "\n".join(
        line for line in LANDING_CONTENT.splitlines() if line.strip()
    )
    st.markdown(landing_html, unsafe_allow_html=True)


# Clear interview data while preserving the current account or demo session.
def reset_app():
    preserved = {
        key: st.session_state.get(key)
        for key in ("view", "auth_user", "demo_mode")
    }
    for key in list(st.session_state.keys()):
        if key not in preserved:
            del st.session_state[key]
    st.session_state.update(preserved)
    st.session_state["step"] = "name"
    st.session_state["chat"] = []
    st.session_state["typed_message_keys"] = []
    st.query_params.clear()


def page_for_step(step):
    if step in ("name", "role", "resume"):
        return "details"
    if step == "choose":
        return "format"
    if step in ("video", "text", "scoring"):
        return "interview"
    return "feedback"


def first_incomplete_details_step():
    if not st.session_state["name"]:
        return "name"
    if not st.session_state["role"]:
        return "role"
    return "resume"


def step_for_page(page):
    current_step = st.session_state["step"]
    questions_ready = len(st.session_state["questions"]) == 3
    has_text_answers = any(
        answer.strip() for answer in st.session_state["answers"]
    )
    can_score_video = (
        st.session_state["mode"] == "video"
        and bool(st.session_state["agent_id"])
    )
    can_score_text = (
        st.session_state["mode"] == "text" and has_text_answers
    )

    if page == "details":
        return first_incomplete_details_step()
    if not questions_ready:
        return first_incomplete_details_step()
    if page == "format":
        return "choose"
    if page == "interview":
        if current_step == "video" and st.session_state["agent_id"]:
            return "video"
        if current_step == "text" and st.session_state["mode"] == "text":
            return "text"
        if current_step == "scorecard":
            if st.session_state["mode"] == "video":
                return "video"
            if st.session_state["mode"] == "text":
                return "text"
        if current_step == "scoring":
            if can_score_video or can_score_text:
                return "scoring"
        return "choose"
    if st.session_state["result"] is not None:
        return "scorecard"
    if current_step == "video" and st.session_state["agent_id"]:
        return "video"
    if current_step == "text" and st.session_state["mode"] == "text":
        return "text"
    if current_step == "scoring" and (can_score_video or can_score_text):
        return "scoring"
    return "choose"


def set_interview_step(step):
    st.session_state["view"] = "interview"
    st.session_state["step"] = step
    if "step" in st.query_params:
        del st.query_params["step"]
    st.query_params["view"] = "interview"
    st.query_params["page"] = page_for_step(step)


# Initialize account and interview state without replacing values in use.
def initialize_session():
    if "view" not in st.session_state:
        if st.session_state.get("step") == "landing":
            st.session_state["step"] = "name"
        st.session_state["view"] = "landing"
    defaults = {
        "step": "name",
        "view": "landing",
        "auth_user": "",
        "demo_mode": False,
        "auth_notice": "",
        "auth_notice_type": "error",
        "scroll_target": "",
        "typed_message_keys": [],
        "chat": [],
        "name": "",
        "role": "",
        "resume_text": "",
        "questions": [],
        "mode": "",
        "agent_id": "",
        "answers": [],
        "conversation_text": "",
        "result": None,
        "minutes_left": "unknown",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# Show account controls in a compact top bar instead of a sidebar.
def show_dashboard_header():
    st.markdown(DASHBOARD_STYLE, unsafe_allow_html=True)
    brand, account, restart, sign_out = st.columns([4.3, 2.4, 1.4, 1.2])
    with brand:
        st.markdown(
            '<div class="dashboard-brand"><span class="dashboard-brand-mark">'
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" aria-hidden="true"><rect x="8" y="3" '
            'width="8" height="13" rx="4"/><path d="M5 11a7 7 0 0 0 14 0'
            'M12 18v3m-4 0h8"/></svg></span><span>AI Interviewer</span></div>',
            unsafe_allow_html=True,
        )
    with account:
        if st.session_state["demo_mode"]:
            st.markdown(
                '<div class="dashboard-account-label">SESSION</div>'
                '<div>Guest demo</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="dashboard-account-label">SIGNED IN</div>',
                unsafe_allow_html=True,
            )
            st.caption(st.session_state["auth_user"])
    with restart:
        if st.session_state["step"] != "name" and st.button(
            "Start over", key="dashboard_start_over"
        ):
            reset_app()
            st.rerun()
    with sign_out:
        sign_out_label = (
            "Exit demo" if st.session_state["demo_mode"] else "Log out"
        )
        if st.button(sign_out_label, key="dashboard_sign_out"):
            logout_user()
            st.rerun()
    show_dashboard_progress()


def show_dashboard_progress():
    step = st.session_state["step"]
    active_step = {
        "name": 0,
        "role": 0,
        "resume": 1,
        "choose": 2,
        "video": 2,
        "text": 2,
        "scoring": 3,
        "scorecard": 3,
    }.get(step, 0)
    labels = ("Your details", "Resume", "Interview", "Feedback")
    progress = []
    for index, label in enumerate(labels):
        state = (
            "active" if index == active_step
            else "complete" if index < active_step
            else ""
        )
        progress.append(
            f'<div class="progress-step {state}">'
            f'<span class="progress-number">{index + 1:02}</span>'
            f'<span>{label}</span></div>'
        )
        if index < len(labels) - 1:
            progress.append('<span class="progress-line"></span>')
    st.markdown(
        '<div id="dashboard-progress" aria-label="Interview progress">'
        + "".join(progress)
        + "</div>",
        unsafe_allow_html=True,
    )


# Clear auth form values after their callback has processed them.
def clear_auth_fields(keys):
    for key in keys:
        st.session_state[key] = ""


# Sign in only when the submitted email and password match a stored account.
def handle_login_submit():
    email = st.session_state.get("login_email", "")
    password = st.session_state.get("login_password", "")
    try:
        account_email = authenticate_user(email, password)
    except Exception:
        clear_auth_fields(("login_email", "login_password"))
        st.session_state["auth_notice"] = (
            "We couldn't check your account right now. Please try again."
        )
        st.session_state["auth_notice_type"] = "error"
        return
    clear_auth_fields(("login_email", "login_password"))
    if not account_email:
        st.session_state["auth_notice"] = "Email or password is incorrect."
        st.session_state["auth_notice_type"] = "error"
        return
    st.session_state["auth_user"] = account_email
    st.session_state["demo_mode"] = False
    reset_app()
    st.session_state["view"] = "interview"


# Create an account and send the new user to the login form.
def handle_signup_submit():
    full_name = st.session_state.get("signup_full_name", "")
    email = st.session_state.get("signup_email", "")
    password = st.session_state.get("signup_password", "")
    confirmation = st.session_state.get("signup_confirmation", "")
    try:
        if password != confirmation:
            raise ValueError("The passwords do not match.")
        create_account(email, password, full_name)
        st.session_state["auth_notice"] = (
            "Account created. Log in with your email and password."
        )
        st.session_state["auth_notice_type"] = "success"
        st.session_state["view"] = "login"
        st.session_state["auth_user"] = ""
        st.session_state["demo_mode"] = False
    except ValueError as error:
        st.session_state["auth_notice"] = str(error)
        st.session_state["auth_notice_type"] = "error"
    except Exception:
        st.session_state["auth_notice"] = (
            "We couldn't create your account right now. Please try again."
        )
        st.session_state["auth_notice_type"] = "error"
    clear_auth_fields(
        (
            "signup_full_name",
            "signup_email",
            "signup_password",
            "signup_confirmation",
        )
    )


# Start a guest demo in the same interview flow without creating an account.
def enter_demo():
    reset_app()
    st.session_state["auth_user"] = ""
    st.session_state["demo_mode"] = True
    st.session_state["view"] = "interview"


# Return a signed-in user to the public landing page and clear interview state.
def logout_user():
    reset_app()
    st.session_state["auth_user"] = ""
    st.session_state["demo_mode"] = False
    st.session_state["view"] = "landing"


# Apply internal links and direct interview-page URLs.
def apply_requested_view():
    requested_view = st.query_params.get("view")
    if not requested_view:
        return
    if requested_view == "interview":
        if not (
            st.session_state["auth_user"]
            or st.session_state["demo_mode"]
        ):
            st.session_state["view"] = "login"
            st.query_params.clear()
            return
        requested_page = st.query_params.get("page")
        if requested_page not in (
            "details", "format", "interview", "feedback"
        ):
            legacy_step = st.query_params.get("step")
            if legacy_step in {
                "name", "role", "resume", "choose", "video", "text",
                "scoring", "scorecard",
            }:
                st.session_state["step"] = legacy_step
                requested_page = page_for_step(legacy_step)
            else:
                requested_page = page_for_step(
                    st.session_state["step"]
                )
        resolved_step = step_for_page(requested_page)
        if (
            st.session_state["step"] != resolved_step
            or st.query_params.get("view") != "interview"
            or st.query_params.get("page") != page_for_step(resolved_step)
            or "step" in st.query_params
        ):
            set_interview_step(resolved_step)
        else:
            st.session_state["view"] = "interview"
        return
    elif requested_view == "demo":
        enter_demo()
    elif requested_view == "dashboard":
        st.session_state["view"] = (
            "interview"
            if st.session_state["auth_user"] or st.session_state["demo_mode"]
            else "login"
        )
    elif requested_view in ("landing", "login", "signup"):
        if (
            requested_view in ("login", "signup")
            and st.session_state["auth_user"]
        ):
            st.session_state["view"] = "interview"
        else:
            st.session_state["view"] = requested_view
    st.query_params.clear()


# Display the current one-time login or account-creation message.
def show_auth_notice():
    message = st.session_state["auth_notice"]
    if message:
        if st.session_state["auth_notice_type"] == "success":
            st.success(message)
        else:
            st.error(message)
        st.session_state["auth_notice"] = ""


# Render the professional login page and its one-click demo option.
def show_login_screen():
    st.markdown(AUTH_STYLE, unsafe_allow_html=True)
    st.markdown(
        '<div class="auth-top"><a class="auth-brand" href="?view=landing">'
        '<span class="auth-mark">AI</span>AI Interviewer</a>'
        '<a href="?view=landing">Back to home</a></div>',
        unsafe_allow_html=True,
    )
    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        st.markdown(AUTH_INTRO, unsafe_allow_html=True)
    with right:
        st.markdown(
            '<div class="auth-heading"><h2>Welcome back</h2>'
            '<p>Log in to continue to your interview practice.</p></div>',
            unsafe_allow_html=True,
        )
        show_auth_notice()
        with st.form("login_form"):
            st.text_input("Email address", key="login_email")
            st.text_input(
                "Password", type="password", key="login_password"
            )
            st.form_submit_button(
                "Log in",
                type="primary",
                use_container_width=True,
                on_click=handle_login_submit,
            )
        st.markdown(
            '<div class="auth-footnote">New here? '
            '<a href="?view=signup">Create an account</a></div>',
            unsafe_allow_html=True,
        )
        st.link_button("Try Demo →", "?view=demo", use_container_width=True)
        st.caption("Demo access does not create or use an account.")


# Render the account-creation page with password confirmation.
def show_signup_screen():
    st.markdown(AUTH_STYLE, unsafe_allow_html=True)
    st.markdown(
        '<div class="auth-top"><a class="auth-brand" href="?view=landing">'
        '<span class="auth-mark">AI</span>AI Interviewer</a>'
        '<a href="?view=landing">Back to home</a></div>',
        unsafe_allow_html=True,
    )
    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        st.markdown(AUTH_INTRO, unsafe_allow_html=True)
    with right:
        st.markdown(
            '<div class="auth-heading"><h2>Create your account</h2>'
            '<p>Use an email address and create a password to get started.</p></div>',
            unsafe_allow_html=True,
        )
        show_auth_notice()
        with st.form("signup_form"):
            st.text_input("Full name", key="signup_full_name")
            st.text_input("Email address", key="signup_email")
            st.text_input(
                "Password (at least 8 characters)",
                type="password",
                key="signup_password",
            )
            st.text_input(
                "Confirm password",
                type="password",
                key="signup_confirmation",
            )
            st.form_submit_button(
                "Create account",
                type="primary",
                use_container_width=True,
                on_click=handle_signup_submit,
            )
        st.markdown(
            '<div class="auth-footnote">Already have an account? '
            '<a href="?view=login">Log in</a></div>',
            unsafe_allow_html=True,
        )
        st.caption(
            "Accounts are local to this app installation. "
            "Email verification and password reset are not available."
        )
        st.caption("Or try the app first.")
        st.link_button("Try Demo →", "?view=demo", use_container_width=True)


# Render Arun's message with a short, one-time typing indicator.
def show_interviewer_message(text, message_key=None):
    with st.chat_message("assistant", avatar=str(ARUN_AVATAR_PATH)):
        st.markdown(
            '<div class="chat-sender">Arun</div>',
            unsafe_allow_html=True,
        )
        if (
            message_key
            and message_key not in st.session_state["typed_message_keys"]
        ):
            message = st.empty()
            message.markdown(
                '<div class="typing-indicator" role="status" '
                'aria-label="Arun is typing">Arun is typing'
                '<span class="typing-dots" aria-hidden="true">'
                "<i></i><i></i><i></i></span></div>",
                unsafe_allow_html=True,
            )
            time.sleep(1.4)
            st.session_state["typed_message_keys"].append(message_key)
        else:
            message = st.empty()
        message.write(text)


# Render saved assistant and user messages with consistent, human avatars.
def show_chat():
    rendered_messages = set()
    chat = st.session_state["chat"]
    last_message_index = len(chat) - 1
    for index, item in enumerate(chat):
        if item["who"] == "assistant":
            message_id = (
                item.get("typing_key"),
                item["text"],
            )
            if item.get("typing_key") and message_id in rendered_messages:
                continue
            rendered_messages.add(message_id)
            show_interviewer_message(
                item["text"],
                item.get("typing_key") if index == last_message_index else None,
            )
        else:
            with st.chat_message("user", avatar="🧑"):
                st.markdown(
                    '<div class="chat-sender">You</div>',
                    unsafe_allow_html=True,
                )
                st.write(item["text"])


def remember_interviewer_message(text, message_key):
    if not any(
        item.get("typing_key") == message_key and item["text"] == text
        for item in st.session_state["chat"]
    ):
        st.session_state["chat"].append(
            {
                "who": "assistant",
                "text": text,
                "typing_key": message_key,
            }
        )


def scroll_to_requested_target(target_id):
    if st.session_state.get("scroll_target") != target_id:
        return
    st.session_state["scroll_target"] = ""
    components.html(
        f"""
        <script>
        const target = window.parent.document.getElementById("{target_id}");
        if (target) {{
            target.scrollIntoView({{ behavior: "smooth", block: "start" }});
        }}
        </script>
        """,
        height=0,
    )


# Show the welcome name screen and the first-turn minutes check.
def show_name_screen():
    st.title("Let's get to know you")
    st.write(
        "Practise a real interview with an AI video interviewer. "
        "It takes about 5 minutes."
    )
    if "minutes_checked" not in st.session_state:
        # Check once per browser session rather than on every rerun.
        st.session_state["minutes_checked"] = True
        with st.spinner("Checking free avatar minutes..."):
            try:
                minutes = get_minutes_left()
                st.session_state["minutes_left"] = minutes
            except Exception:
                st.session_state["minutes_left"] = None
    minutes = st.session_state["minutes_left"]
    if isinstance(minutes, (int, float)):
        whole_minutes = int(minutes)
        st.write(
            f"Free avatar minutes left this month: {whole_minutes}"
        )
        if whole_minutes < 2:
            st.warning(
                "The free avatar minutes for this month are used up. "
                "You can still practise in Text mode."
            )
    else:
        st.write("Free avatar minutes left this month: unknown")

    opening_prompt = "Hi! What's your name?"
    remember_interviewer_message(opening_prompt, "opening")
    show_chat()
    submitted_name = st.chat_input("Type your name and press Enter")
    if submitted_name is not None:
        if not submitted_name.strip():
            st.error("Please type your name so I know what to call you.")
        else:
            name = clean_one_line(submitted_name, 40)
            st.session_state["name"] = name
            st.session_state["chat"].append({"who": "user", "text": name})
            set_interview_step("role")
            st.rerun()


# Show the role question and save a cleaned role answer.
def show_role_screen():
    st.title("Choose your target role")
    role_prompt = (
        f"Nice to meet you, {st.session_state['name']}! "
        "Which role are you applying for?"
    )
    remember_interviewer_message(role_prompt, "role_prompt")
    show_chat()
    st.caption("For example: AI Engineer, Software Developer")
    submitted_role = st.chat_input(
        "Type the role, for example AI Engineer"
    )
    if submitted_role is not None:
        if not submitted_role.strip():
            st.error("Please type the role you are applying for.")
        else:
            role = clean_one_line(submitted_role, 60)
            st.session_state["role"] = role
            st.session_state["chat"].append({"who": "user", "text": role})
            st.session_state["scroll_target"] = "resume-upload"
            set_interview_step("resume")
            st.rerun()


# Show resume upload, read it, and request exactly three questions.
def show_resume_screen():
    st.title("Add your resume")
    remember_interviewer_message(
        "Great. Please upload your resume as a PDF.", "resume_prompt"
    )
    show_chat()

    st.markdown(
        '<div id="resume-upload"></div>',
        unsafe_allow_html=True,
    )
    uploaded = st.file_uploader(
        "Upload your resume (PDF only, up to 5 MB)",
        type=["pdf"],
    )
    continue_button = st.button("Continue", disabled=uploaded is None)
    st.caption(
        "Your resume text is sent to an AI service to write your questions. "
        "This app does not store it anywhere."
    )
    if not continue_button:
        scroll_to_requested_target("resume-upload")
        return

    try:
        with st.spinner("Reading your resume..."):
            resume_text = read_resume(uploaded)
    except Exception as error:
        st.error(str(error))
        return

    try:
        with st.spinner("Writing your interview questions..."):
            questions = make_questions(
                st.session_state["role"], resume_text
            )
    except Exception as error:
        st.error(str(error))
        if st.button("Try again"):
            try:
                # Repeat only the question-writing step, not PDF reading.
                with st.spinner("Writing your interview questions..."):
                    questions = make_questions(
                        st.session_state["role"], resume_text
                    )
                st.session_state["resume_text"] = resume_text
                st.session_state["questions"] = questions
                st.session_state["chat"].append(
                    {"who": "user", "text": "Resume uploaded."}
                )
                st.session_state["chat"].append(
                    {
                        "who": "assistant",
                        "text": (
                            f"Your 3 questions are ready, "
                            f"{st.session_state['name']}."
                        ),
                        "typing_key": "questions_ready",
                    }
                )
                st.session_state["scroll_target"] = (
                    "interview-format-options"
                )
                set_interview_step("choose")
                st.rerun()
            except Exception as retry_error:
                st.error(str(retry_error))
        return

    st.session_state["resume_text"] = resume_text
    st.session_state["questions"] = questions
    st.session_state["chat"].append(
        {"who": "user", "text": "Resume uploaded."}
    )
    st.session_state["chat"].append(
        {
            "who": "assistant",
            "text": f"Your 3 questions are ready, "
                    f"{st.session_state['name']}.",
            "typing_key": "questions_ready",
        }
    )
    st.session_state["scroll_target"] = "interview-format-options"
    set_interview_step("choose")
    st.rerun()


# Present video and text choices and create a new avatar when requested.
def show_choose_screen():
    st.title("Choose your interview format")
    remember_interviewer_message(
        "How would you like to take the interview?", "mode_prompt"
    )
    show_chat()

    st.markdown(
        '<div id="interview-format-options"></div>',
        unsafe_allow_html=True,
    )
    left, right = st.columns(2)
    minutes = st.session_state["minutes_left"]
    video_disabled = isinstance(minutes, (int, float)) and minutes < 2
    with left:
        video_button = st.button(
            "Start video interview",
            disabled=video_disabled,
            type="primary",
            key="start_video_interview",
        )
        st.caption(
            "Uses up to 2 free avatar minutes. "
            "Allow your microphone when the browser asks."
        )
    with right:
        text_button = st.button("Use text mode")
        st.caption(
            "Same 3 questions, but you type your answers."
        )

    if video_disabled:
        st.warning(
            "The free avatar minutes for this month are used up. "
            "You can still practise in Text mode."
        )
    if text_button:
        st.session_state["chat"].append(
            {"who": "user", "text": "Text interview"}
        )
        st.session_state["mode"] = "text"
        st.session_state["scroll_target"] = "text-interview-questions"
        set_interview_step("text")
        st.rerun()
    if video_button:
        try:
            with st.spinner("Getting your video interviewer ready..."):
                agent_id = create_interviewer(
                    st.session_state["name"],
                    st.session_state["role"],
                    st.session_state["questions"],
                )
            st.session_state["agent_id"] = agent_id
            st.session_state["chat"].append(
                {"who": "user", "text": "Video interview"}
            )
            st.session_state["mode"] = "video"
            st.session_state["scroll_target"] = "video-interview-frame"
            set_interview_step("video")
            st.rerun()
        except Exception as error:
            st.error(str(error))
    scroll_to_requested_target("interview-format-options")


# Embed the Beyond Presence interview page and let the user finish.
def show_video_screen():
    st.title(f"Your interview, {st.session_state['name']}")
    show_chat()
    st.write(
        "Allow your microphone when your browser asks. "
        "The interviewer will greet you and ask 3 short questions, "
        "one at a time. Speak your answer, then wait for the next question. "
        "The interview lasts about 90 seconds and ends by itself after at most "
        "2 minutes."
    )
    agent_id = st.session_state["agent_id"]
    iframe = (
        f'<iframe src="https://bey.chat/{agent_id}" '
        'allow="camera; microphone; fullscreen" allowfullscreen '
        'style="width:100%; height:600px; border:none; '
        'border-radius:12px;"></iframe>'
    )
    st.markdown(
        '<div id="video-interview-frame"></div>',
        unsafe_allow_html=True,
    )
    components.html(iframe, height=620)
    st.link_button(
        "Video not showing? Open it in a new tab",
        f"https://bey.chat/{agent_id}",
        use_container_width=False,
    )
    if st.button("I finished the interview"):
        set_interview_step("scoring")
        st.rerun()
    scroll_to_requested_target("video-interview-frame")


# Collect three typed answers and send them to the scoring screen.
def show_text_screen():
    st.title(f"Text interview for {st.session_state['role']}")
    show_chat()
    st.write("Answer each question in a few sentences.")
    submitted_answers = []
    st.markdown(
        '<div id="text-interview-questions"></div>',
        unsafe_allow_html=True,
    )
    for index, question in enumerate(st.session_state["questions"]):
        st.markdown(
            f"**Question {index + 1} of 3: {question}**"
        )
        answer = st.text_area(
            f"Answer {index + 1}",
            key=f"answer_{index}",
            height=150,
            placeholder="Type your answer here",
            label_visibility="hidden",
        )
        submitted_answers.append(answer)

    if st.button("Submit my answers"):
        if not any(answer.strip() for answer in submitted_answers):
            st.error("Please answer at least one question before submitting.")
        else:
            st.session_state["answers"] = [
                answer if answer.strip() else "" 
                for answer in submitted_answers
            ]
            set_interview_step("scoring")
            st.rerun()
    scroll_to_requested_target("text-interview-questions")


# Fetch video transcript or use typed answers, then score the interview.
def show_scoring_screen():
    conversation_text = ""
    if st.session_state["mode"] == "video":
        try:
            with st.spinner("Collecting what was said in your interview..."):
                conversation_text = get_conversation_text(
                    st.session_state["agent_id"]
                )
            st.session_state["conversation_text"] = conversation_text
        except Exception as error:
            message = str(error)
            st.error(message)
            left, right = st.columns(2)
            with left:
                if "I couldn't get the interview transcript" in message:
                    if st.button("Try again"):
                        st.rerun()
                elif "I didn't hear any answers" in message:
                    if st.button("Try the video interview again"):
                        set_interview_step("choose")
                        st.rerun()
            with right:
                if st.button("Use text mode"):
                    st.session_state["mode"] = "text"
                    set_interview_step("text")
                    st.rerun()
            return
    else:
        lines = []
        for index, answer in enumerate(st.session_state["answers"]):
            lines.append(
                f"Question {index + 1}: "
                f"{st.session_state['questions'][index]} "
                f"Answer {index + 1}: {answer}"
            )
        conversation_text = "\n".join(lines)
        st.session_state["conversation_text"] = conversation_text

    try:
        with st.spinner("Scoring your answers..."):
            result = score_interview(
                st.session_state["role"],
                st.session_state["resume_text"],
                st.session_state["questions"],
                conversation_text,
            )
        st.session_state["result"] = result
        set_interview_step("scorecard")
        st.rerun()
    except Exception as error:
        st.error(str(error))
        if st.button("Try again"):
            st.rerun()


# Display the normalized scorecard and optional fresh-start action.
def show_scorecard_screen():
    st.title("Your interview scorecard")
    st.caption(
        f"{st.session_state['name']} · {st.session_state['role']}"
    )
    result = st.session_state["result"]
    left, right = st.columns(2)
    left.metric(
        "Interview score",
        f"{result['interview_score']} / 100",
    )
    right.metric(
        "Resume fit for this role",
        f"{result['resume_fit_percent']}%",
    )

    st.subheader("How you did, question by question")
    for index, answer in enumerate(result["answers"]):
        title = (
            f"Q{index + 1}: {answer['question']}  "
            f"·  {answer['score']}/10"
        )
        with st.expander(title):
            st.write("What you said:")
            st.write(answer["summary"])
            st.write("What was missing:")
            if answer["missing"]:
                for point in answer["missing"]:
                    st.write(f"- {point}")
            else:
                st.write("Nothing important was missing.")

    st.subheader("Skills missing from your resume")
    for skill in result["missing_skills"]:
        st.write(f"- {skill}")

    st.subheader("One project to add to your resume")
    st.info(result["project_idea"])

    if st.button("Start a new interview"):
        reset_app()
        st.rerun()


# Initialize state and route the public, account, demo, and interview pages.
initialize_session()
apply_requested_view()
if (
    st.session_state["view"] == "interview"
    and not st.session_state["auth_user"]
    and not st.session_state["demo_mode"]
):
    st.session_state["view"] = "login"
if (
    st.session_state["view"] == "interview"
    and not st.query_params.get("page")
):
    set_interview_step(st.session_state["step"])

# Render the selected page and keep unexpected UI errors friendly.
try:
    if st.session_state["view"] == "landing":
        show_landing_page()
    elif st.session_state["view"] == "login":
        show_login_screen()
    elif st.session_state["view"] == "signup":
        show_signup_screen()
    else:
        show_dashboard_header()
        if st.session_state["step"] == "name":
            show_name_screen()
        elif st.session_state["step"] == "role":
            show_role_screen()
        elif st.session_state["step"] == "resume":
            show_resume_screen()
        elif st.session_state["step"] == "choose":
            show_choose_screen()
        elif st.session_state["step"] == "video":
            show_video_screen()
        elif st.session_state["step"] == "text":
            show_text_screen()
        elif st.session_state["step"] == "scoring":
            show_scoring_screen()
        elif st.session_state["step"] == "scorecard":
            show_scorecard_screen()
        else:
            set_interview_step("name")
            st.rerun()
except Exception:
    st.error(
        "Something went wrong. Please click Start over and try again."
    )
