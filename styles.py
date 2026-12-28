import streamlit as st
from html import escape
import base64
from pathlib import Path

def apply():
    st.markdown('''<style>
    .block-container {padding-top:6rem;max-width:1500px;}
    [data-testid="stSidebar"] {border-right:1px solid #203438;}
    [data-testid="stMetric"],.ledger-card {background:#101719!important;border:1px solid #24383b!important;border-radius:16px;padding:18px;}
    h1,h2,h3,.brand {font-family:Consolas,"Courier New",monospace!important;letter-spacing:-.045em;}
    [data-testid="stSidebar"] .stButton button {width:100%;justify-content:flex-start;text-align:left;border:1px solid transparent;border-radius:9px;background:#141b1b;color:#dce7e5;min-height:42px;padding:8px 13px;}
    [data-testid="stSidebar"] .stButton button p {font-size:15px;white-space:normal;text-align:left;}
    [data-testid="stSidebar"] .stButton button[kind="primary"], [data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {background:#173331;color:#35d8bc;border-color:#28615c;box-shadow:inset 3px 0 #35d8bc;}
    [data-testid="stSidebar"] .stButton button:hover {background:#203332;border-color:#35d8bc;color:#35d8bc;}
    [data-testid="stSidebar"] hr {margin:8px 0;border-color:#263333;}
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p, .ledger-card small {color:#c4d2dc!important;opacity:1!important;}
    .ledger-card {color:#e5edf7!important;}
    .brand {font-size:28px;font-weight:900;color:#16c7d5;}
    .stButton button,.stDownloadButton button {border-radius:22px;border-color:#345459;}
    .trace-hero {position:relative;overflow:hidden;isolation:isolate;min-height:205px;padding:30px;border:1px solid #254449;border-radius:20px;background:#080e10;display:flex;flex-direction:column;justify-content:center;}
    .trace-art {position:absolute;inset:0 0 0 auto;width:70%;height:100%;object-fit:cover;z-index:-2;opacity:.7;}
    .trace-hero:before {content:'';position:absolute;inset:0;background:linear-gradient(90deg,#080e10 8%,#080e10d9 40%,transparent);z-index:-1;}
    .trace-title {font:bold clamp(30px,5vw,62px)/1.15 Consolas,"Courier New",monospace;color:#16c7d5;letter-spacing:-.06em;overflow-wrap:anywhere;}
    .eyebrow {color:#16c7d5;font:12px Consolas,monospace;letter-spacing:2px;margin-bottom:15px;}
    .trace-sub {color:#b5c6ca;margin-top:16px;font-size:14px;max-width:75%;}
    .trace-intro {padding:12px 18px;border:1px solid #16c7d5;color:#16c7d5;border-radius:10px;font-family:Consolas,monospace;margin-bottom:12px;}
    </style>''',unsafe_allow_html=True)

def motion():
    st.markdown('''<style>
    @keyframes traceEnter {from {opacity:0;transform:translateY(14px)} to {opacity:1;transform:translateY(0)}}
    @keyframes traceType {from {clip-path:inset(0 100% 0 0)} to {clip-path:inset(0 0 0 0)}}
    @keyframes traceDrift {from {transform:scale(1)} to {transform:scale(1.09) translateX(-1%)}}
    @media (prefers-reduced-motion:no-preference) {
    .trace-hero,.trace-intro,.block-container h2,.block-container h3,[data-testid="stMetric"],.ledger-card,[data-testid="stDataFrame"],[data-testid="stPlotlyChart"] {animation:traceEnter .55s ease-out both;}
    .trace-title {animation:traceEnter .45s ease-out both;}
    .trace-sub {animation:traceEnter .6s .25s both;}
    .trace-art {animation:traceDrift 12s ease-in-out infinite alternate;}
    [data-testid="column"]:nth-child(2) [data-testid="stMetric"] {animation-delay:.1s;}
    [data-testid="column"]:nth-child(3) [data-testid="stMetric"] {animation-delay:.2s;}
    [data-testid="column"]:nth-child(4) [data-testid="stMetric"] {animation-delay:.3s;}
    .stButton button,.stDownloadButton button,[data-testid="stMetric"],.ledger-card {transition:transform .2s,border-color .2s,box-shadow .2s;}
    .stButton button:hover,.stDownloadButton button:hover,.ledger-card:hover {transform:translateY(-2px);border-color:#16c7d5;box-shadow:0 0 20px #16c7d533;}
    }
    </style>''',unsafe_allow_html=True)

def hero(title,page):
    names=['Обзор','Транзакции','Риски','Граф','Расследования','Сообщества','Отчёты','AI Copilot','Audit Ledger']
    idx=names.index(page) if page in names else 0
    path=Path(__file__).parent/'assets'/f'{idx}.svg'
    art=base64.b64encode(path.read_bytes()).decode('ascii') if path.exists() else ''
    st.markdown(f'<section class="trace-hero" data-page="{idx}"><img class="trace-art" alt="" src="data:image/svg+xml;base64,{art}"><div class="eyebrow">TRACE LITE / 04.1 · CYBER INTELLIGENCE</div><div class="trace-title" role="heading" aria-level="1">{escape(title)}</div><div class="trace-sub">Follow the money. Reveal the network. Protect the people.</div></section>',unsafe_allow_html=True)
