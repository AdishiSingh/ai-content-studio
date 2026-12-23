"""CSS for the Streamlit frontend."""

CSS = """
<style>
.stApp {
  background:
    radial-gradient(900px 500px at 10% -10%, rgba(124,92,255,.22), transparent 60%),
    radial-gradient(800px 500px at 100% 0%, rgba(59,130,246,.16), transparent 60%),
    #0b0e1f;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 920px; padding-top: 3.5rem; padding-bottom: 4rem; }

.hero { text-align: center; margin-bottom: 1.6rem; }
.badge {
  display: inline-block; padding: .3rem .85rem; border-radius: 99px;
  border: 1px solid rgba(139,124,255,.4); background: rgba(124,92,255,.14);
  color: #c4b9ff; font-size: .78rem; font-weight: 600;
}
.hero h1 {
  margin: .7rem 0 .2rem; padding: 0; font-size: clamp(2rem, 6vw, 3rem);
  letter-spacing: -.03em;
  background: linear-gradient(90deg, #fff, #b7a9ff 55%, #7fb4ff);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero p { color: #a3a9c7; margin: 0; }

.stTextArea textarea { font-size: 1rem; line-height: 1.6; }
.stButton button, .stDownloadButton button { border-radius: 12px; font-weight: 600; }
.stButton button[kind="primary"] {
  background: linear-gradient(90deg, #7c5cff, #4f8cff); border: 0;
  box-shadow: 0 8px 24px rgba(124,92,255,.3);
}

.stages { display: grid; grid-template-columns: repeat(3, 1fr); gap: .75rem; margin: .5rem 0 1rem; }
.stage, .card, .empty {
  background: rgba(24,29,58,.75); border: 1px solid rgba(148,155,210,.16);
  border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,.22);
}
.stage { padding: .9rem 1rem; }
.stage .icon { font-size: 1.3rem; }
.stage .name { font-weight: 600; font-size: .9rem; margin: .3rem 0; }
.stage .status { font-size: .78rem; color: #8f96b8; }
.stage.processing { border-color: #7c5cff; } .stage.processing .status { color: #b7a9ff; }
.stage.completed { border-color: rgba(74,222,128,.45); } .stage.completed .status { color: #6ee7a0; }
.stage.failed { border-color: rgba(248,113,113,.6); } .stage.failed .status { color: #fca5a5; }

.card, .empty { padding: 1.3rem 1.4rem; }
.card { white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.7; margin-top: .5rem; }
.card.final {
  border-color: rgba(139,124,255,.6);
  background: linear-gradient(145deg, rgba(124,92,255,.2), rgba(59,130,246,.1));
  font-size: 1.08rem;
}
.empty { text-align: center; color: #a3a9c7; border-style: dashed; padding: 2.2rem 1.4rem; }

@media (max-width: 640px) {
  .stages { grid-template-columns: 1fr; }
  .block-container { padding-left: 1rem; padding-right: 1rem; }
}
</style>
"""
