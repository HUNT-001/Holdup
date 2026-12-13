"""Holdup: check a pitch deck against your own evidence before investors do."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from holdup.core import build_report, check_claims, check_size, extract_claims
from holdup.documents import TYPES, DocumentError, read_document
from holdup.llm import LLM, PROVIDERS, LLMError

SAMPLES = ("pitch_deck.md", "interview_owner.md", "pilot_metrics.csv")
ICONS = {"contradicted": "🔴", "unsupported": "🟠", "supported": "🟢"}


def plain(text: str) -> str:
    """Stop Streamlit reading dollar amounts as maths."""
    return text.replace("$", "\\$")


def server_key(provider: str) -> str | None:
    """A key from Streamlit secrets (hosted) or the environment (local)."""
    name = PROVIDERS[provider][2]
    if not name:
        return None
    try:
        return str(st.secrets[name])
    except (KeyError, FileNotFoundError):  # no secrets file, or key not set there
        return None


st.set_page_config(page_title="Holdup", page_icon="🔎")
st.title("Holdup")
st.caption("Finds pitch claims your own evidence does not support. You make every call.")
state = st.session_state

with st.sidebar:
    provider = st.selectbox("Free model provider", list(PROVIDERS), help="Ollama works only when run locally.")
    key = st.text_input("Free-tier API key (optional if set on the server)", type="password")
    model = st.text_input("Model (blank for default)")
    st.caption("Uploads are sent to the chosen provider. Do not upload data you may not share.")
    if st.button("Start over"):
        state.clear()
        st.rerun()

st.header("1. Upload")
use_sample = st.toggle("Use the fictional sample company")
deck_file = st.file_uploader("Pitch deck", type=TYPES, disabled=use_sample)
note_files = st.file_uploader(
    "Evidence: interviews, data, notes", type=TYPES, accept_multiple_files=True, disabled=use_sample
)

if st.button("Extract claims", type="primary"):
    try:
        if use_sample:
            files = [(name, (ROOT / "sample" / name).read_bytes()) for name in SAMPLES]
        elif deck_file:
            files = [(f.name, f.getvalue()) for f in [deck_file, *note_files]]
        else:
            raise DocumentError("Upload a pitch deck first.")
        sources = {}
        for name, data in files:  # the deck goes first; repeated names must not overwrite it
            label, n = name, 1
            while label in sources:
                n += 1
                label = f"{name} ({n})"
            sources[label] = read_document(name, data)
        check_size(*sources.values())  # fail before spending a model call
        llm = LLM(provider, model=model.strip() or None, api_key=key.strip() or server_key(provider))
        with st.spinner("Reading the deck"):
            claims = extract_claims(llm, next(iter(sources.values())))
        if not claims:
            raise LLMError("No checkable claims were found. Try again or use a fuller deck.")
        state.update(sources=sources, llm=llm, claims=claims, findings=None, run=state.get("run", 0) + 1, started=time.monotonic())
    except (LLMError, ValueError) as exc:
        st.error(str(exc))

if state.get("claims"):
    st.header("2. Checkpoint: review the claims")
    st.write("Untick claims you don't want checked, or edit their wording. `in_deck` marks a verified quote.")
    edited = st.data_editor(
        pd.DataFrame(state.claims),
        key=f"claims{state.run}",
        hide_index=True,
        disabled=["id", "quote", "category", "in_deck"],
        column_order=["keep", "claim", "quote", "in_deck"],
    )
    if st.button("Check approved claims", type="primary"):
        approved = [
            row for row in edited.to_dict("records") if row["keep"] and str(row["claim"] or "").strip()
        ]
        for name in [k for k in state if str(k).startswith("note")]:
            del state[name]  # comments from an earlier check must not carry over
        try:
            if not approved:
                raise ValueError("Keep at least one claim.")
            with st.spinner("Checking against your evidence"):
                state.findings = check_claims(state.llm, approved, state.sources)
            state.approved = {row["id"]: row for row in approved}
        except (LLMError, ValueError) as exc:
            st.error(str(exc))

if state.get("findings"):
    st.header("3. Checkpoint: accept or challenge each finding")
    for index, finding in enumerate(state.findings):
        label = f"{ICONS[finding['verdict']]} {finding['id']} {finding['verdict']}: {plain(finding['claim'])}"
        with st.expander(label, expanded=finding["decision"] == "pending" and finding["verdict"] != "supported"):
            if finding["evidence"]:
                st.markdown(f"**Source:** {plain(finding['source'])}")
                st.code(finding["evidence"], language=None, wrap_lines=True)
            if finding["note"]:
                st.warning(finding["note"])
            st.write(plain(finding["reasoning"]))
            st.write(f"**Fix:** {plain(finding['fix'])}")
            comment = st.text_input("Your comment or objection", key=f"note{finding['id']}")
            accept, reject, challenge = st.columns(3)
            if accept.button("Accept", key=f"a{finding['id']}"):
                finding.update(decision="accept", founder_comment=comment)
                st.rerun()
            if reject.button("Reject", key=f"r{finding['id']}"):
                finding.update(decision="reject", founder_comment=comment)
                st.rerun()
            if challenge.button("Challenge", key=f"x{finding['id']}", disabled=not comment):
                try:
                    claim = state.approved[finding["id"]]
                    updated = check_claims(state.llm, [claim], state.sources, objection=comment)[0]
                    updated["founder_comment"] = comment
                    state.findings[index] = updated
                    st.rerun()
                except (LLMError, ValueError) as exc:
                    st.error(str(exc))
            st.caption(f"Your decision: {finding['decision']}")

    st.header("4. Export")
    minutes = (time.monotonic() - state.started) / 60
    report = build_report(state.findings, state.llm.usage, state.llm.provider, state.llm.model, minutes)
    reviewed = any(f["decision"] != "pending" for f in state.findings)
    st.download_button("Download report", report, "holdup_report.md", disabled=not reviewed)
    if not reviewed:
        st.info("Review at least one finding to export.")
