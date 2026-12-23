"""AI Content Studio - Streamlit frontend. Run with: streamlit run app.py"""

import html
import json
import logging
import os

import groq
import streamlit as st
from dotenv import load_dotenv
from langchain_core.callbacks import BaseCallbackHandler

from styles import CSS

# (graph node name, state key, UI label, icon)
STAGES = [
    ("Editor Node", "edited_text", "Grammar & Editing", "✏️"),
    ("Script Node", "script_text", "YouTube Script Generation", "🎬"),
    ("Translation Node", "final_output", "Hinglish Translation", "🌐"),
]
STATUS_TEXT = {
    "waiting": "○ Waiting",
    "processing": "◐ Processing",
    "completed": "✓ Completed",
    "failed": "✕ Failed",
}


class ProgressTracker(BaseCallbackHandler):
    """Follows node start/end events while app.invoke() runs."""

    run_inline = True

    def __init__(self, on_change):
        self.statuses = {node: "waiting" for node, *_ in STAGES}
        self.outputs = {}
        self._runs = {}
        self._on_change = on_change

    def on_chain_start(self, serialized, inputs, *, run_id, **kwargs):
        name = kwargs.get("name")
        if name in self.statuses:
            self._runs[run_id] = name
            self._set(name, "processing")

    def on_chain_end(self, outputs, *, run_id, **kwargs):
        node = self._runs.pop(run_id, None)
        if node:
            self.outputs.update(outputs)
            self._set(node, "completed")

    def on_chain_error(self, error, *, run_id, **kwargs):
        node = self._runs.pop(run_id, None)
        if node:
            self._set(node, "failed")

    def _set(self, node, status):
        self.statuses[node] = status
        self._on_change(self.statuses)


def init_state():
    st.session_state.setdefault("raw_input", "")
    st.session_state.setdefault("outputs", {})
    st.session_state.setdefault("statuses", {node: "waiting" for node, *_ in STAGES})
    st.session_state.setdefault("notice", None)  # (kind, message)


def clear_all():
    st.session_state.raw_input = ""
    for key in ("outputs", "statuses", "notice"):
        st.session_state.pop(key, None)


def render_header():
    st.markdown(
        '<div class="hero"><span class="badge">⚡ Powered by LangGraph + Groq</span>'
        "<h1>AI Content Studio</h1>"
        "<p>Transform your ideas into engaging YouTube content.</p></div>",
        unsafe_allow_html=True,
    )


def render_progress(slot, statuses):
    cards = "".join(
        f'<div class="stage {statuses[node]}"><div class="icon">{icon}</div>'
        f'<div class="name">{i}. {html.escape(label)}</div>'
        f'<div class="status">{STATUS_TEXT[statuses[node]]}</div></div>'
        for i, (node, _, label, icon) in enumerate(STAGES, 1)
    )
    slot.markdown(f'<div class="stages">{cards}</div>', unsafe_allow_html=True)


def friendly_error(error):
    """Turn an API exception into a safe, readable message."""
    if isinstance(error, groq.AuthenticationError):
        return "Groq rejected the API key. Check GROQ_API_KEY in your .env file."
    if isinstance(error, groq.RateLimitError):
        return "Groq rate limit reached. Wait a minute or try shorter input."
    if isinstance(error, groq.APIConnectionError):
        return "Could not reach Groq. Check your internet connection and try again."
    if isinstance(error, groq.NotFoundError):
        return "Groq could not find the model. Check that it is still available to your account."
    if isinstance(error, groq.APIStatusError):
        return f"Groq returned an error (HTTP {error.status_code}). Please try again."
    return "Something went wrong. See the terminal for details."


def generate(raw_input, progress_slot):
    st.session_state.outputs = {}
    st.session_state.notice = None

    if not os.getenv("GROQ_API_KEY"):
        st.session_state.notice = ("error", "GROQ_API_KEY is missing. Add it to a .env file and try again.")
        return

    tracker = ProgressTracker(lambda statuses: render_progress(progress_slot, statuses))
    render_progress(progress_slot, tracker.statuses)

    try:
        with st.spinner("Creating your content..."):
            # Imported here so a missing key shows a message instead of a crash.
            from workflow import app as pipeline

            result = pipeline.invoke({"raw_input": raw_input}, config={"callbacks": [tracker]})
        st.session_state.outputs = {key: result[key] for _, key, *_ in STAGES}
        st.session_state.notice = ("success", "Your content is ready.")
    except Exception as error:
        logging.exception("Pipeline failed")
        st.session_state.outputs = tracker.outputs  # keep stages that did finish
        st.session_state.notice = ("error", friendly_error(error))

    st.session_state.statuses = tracker.statuses
    render_progress(progress_slot, tracker.statuses)


def copy_button(text):
    payload = json.dumps(text).replace("<", "\\u003c")
    st.iframe(
        f"""
        <style>
          body {{ margin: 0; background: transparent; }}
          button {{ font: 600 14px sans-serif; color: #e8e9f5; cursor: pointer;
            background: #1b2044; border: 1px solid #414a80; border-radius: 10px; padding: 8px 18px; }}
          button:hover {{ border-color: #8b7cff; }}
        </style>
        <button id="copy">📋 Copy</button>
        <script>
          const text = {payload};
          const button = document.getElementById("copy");
          function fallback() {{
            const area = document.createElement("textarea");
            area.value = text; document.body.appendChild(area); area.select();
            const ok = document.execCommand("copy"); area.remove(); return ok;
          }}
          button.onclick = async () => {{
            let ok = true;
            try {{ await navigator.clipboard.writeText(text); }} catch (e) {{ ok = fallback(); }}
            button.textContent = ok ? "✓ Copied" : "Copy failed";
            setTimeout(() => button.textContent = "📋 Copy", 1500);
          }};
        </script>
        """,
        height=42,
    )


def build_download(outputs):
    return "\n\n".join(
        f"=== {label.upper()} ===\n\n{outputs[key]}"
        for _, key, label, _ in STAGES
        if key in outputs
    )


def render_results(outputs):
    if not outputs:
        st.markdown(
            '<div class="empty">✨ <b>Your content will appear here</b><br>'
            "Add an idea above and select Generate Content.</div>",
            unsafe_allow_html=True,
        )
        return

    tabs = st.tabs(["✏️ Edited Text", "🎬 YouTube Script", "⭐ Final Hinglish"])
    for tab, (_, key, *_) in zip(tabs, STAGES):
        with tab:
            text = outputs.get(key)
            if not text:
                st.info("This output was not generated.")
                continue
            style = "card final" if key == "final_output" else "card"
            # Entities keep blank lines and symbols from being read as Markdown.
            safe = html.escape(text).replace("\n", "&#10;")
            for symbol in "\\`*_[]$~":
                safe = safe.replace(symbol, f"&#{ord(symbol)};")
            st.markdown(f'<div class="{style}">{safe}</div>', unsafe_allow_html=True)
            copy_button(text)

    st.download_button(
        "⬇️ Download TXT",
        data=build_download(outputs),
        file_name="ai_content_studio.txt",
        mime="text/plain",
        on_click="ignore",
        width="stretch",
    )


def main():
    load_dotenv()
    st.set_page_config(page_title="AI Content Studio", page_icon="🎬", layout="centered")
    st.markdown(CSS, unsafe_allow_html=True)
    init_state()
    render_header()

    st.text_area(
        "Your content",
        key="raw_input",
        height=200,
        placeholder="Enter your raw content or ideas here...",
        label_visibility="collapsed",
    )
    left, right = st.columns([3, 1])
    clicked = left.button("✨ Generate Content", type="primary", width="stretch")
    right.button("🗑️ Clear", on_click=clear_all, width="stretch")

    st.markdown("#### Workflow")
    progress_slot = st.empty()
    render_progress(progress_slot, st.session_state.statuses)

    if clicked:
        raw_input = st.session_state.raw_input.strip()
        if raw_input:
            generate(raw_input, progress_slot)
        else:
            st.warning("Please enter some content before generating.")

    if st.session_state.notice:
        kind, message = st.session_state.notice
        getattr(st, kind)(message)

    st.markdown("#### Results")
    render_results(st.session_state.outputs)


main()
