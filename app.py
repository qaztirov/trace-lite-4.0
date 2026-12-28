"""TRACE Lite 4.2 • Streamlit host. Uploaded datasets stay in the current session."""

import streamlit as st
import streamlit.components.v1 as components
from service import ROOT, sample, handle

st.set_page_config(
    page_title="TRACE Lite · 4.2", layout="wide", initial_sidebar_state="collapsed"
)
st.markdown(
    """<style>
header,footer,#MainMenu,[data-testid=stToolbar]{display:none!important}
.block-container{padding:0!important;max-width:none!important}
[data-testid=stVerticalBlock]{gap:0!important}
[data-testid=stElementContainer]:has(iframe){position:fixed;inset:0;z-index:30;background:#050d19}
iframe[title*="trace_workspace"]{position:fixed;inset:0;width:100vw!important;height:100dvh!important;border:0}
.stApp{background:#050d19}
</style>""",
    unsafe_allow_html=True,
)
workspace = components.declare_component("trace_workspace", path=str(ROOT / "web"))


@st.cache_data(show_spinner=False)
def builtin(name, revision):
    return sample(name)


def load(name):
    return builtin(name, "4.2-release-3")


s = st.session_state
if "data" not in s:
    with st.spinner("TRACE Lite  /  Анализ переводов…"):
        s.data = load("main")
msg = workspace(
    dataset=s.data,
    reply=s.get("reply", {}),
    ledger=s.get("journals", {}).get(s.data["hash"], []),
    key="work42",
    default=None,
)
if msg and msg.get("req") != s.get("last"):
    s.last = msg["req"]
    try:
        reply = handle(msg, s, load)
    except Exception as e:
        code = str(e)
        safe = {
            "rows",
            "range",
            "labels",
            "length",
            "scope",
            "integrity",
            "consent",
            "stale",
            "oversize",
            "network",
            "dense",
        }
        if code not in safe:
            code = (
                "labels"
                if msg["cmd"] == "labels"
                else "csv" if msg["cmd"] in ["inspect", "apply"] else "operation"
            )
        reply = {"error": code}
    s.reply = dict(reply, req=s.last, cmd=msg["cmd"])
    st.rerun()
