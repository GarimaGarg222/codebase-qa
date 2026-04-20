import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="CodeChat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Sora:wght@300;400;500;600;700;800&display=swap');

    :root {
        --bg-deep:      #0a1628;
        --bg-main:      #0d1f2d;
        --bg-sidebar:   #091520;
        --bg-card:      rgba(255,255,255,0.06);
        --bg-card-hover:rgba(255,255,255,0.10);
        --teal:         #00c9a7;
        --teal-dark:    #00a886;
        --teal-soft:    rgba(0,201,167,0.15);
        --teal-glow:    rgba(0,201,167,0.35);
        --glass:        rgba(255,255,255,0.07);
        --glass-border: rgba(255,255,255,0.12);
        --text-main:    #e8f4f0;
        --text-muted:   #7a9e92;
        --text-dim:     #4a6e62;
        --user-bubble:  #00c9a7;
        --bot-bubble:   rgba(255,255,255,0.08);
        --shadow:       0 8px 32px rgba(0,0,0,0.4);
        --glow:         0 0 20px rgba(0,201,167,0.3);
    }

    * { box-sizing: border-box; }

    .stApp {
        background: radial-gradient(ellipse at top left, #0f2a1e 0%, #0a1628 40%, #091520 100%);
        font-family: 'Sora', sans-serif;
        color: var(--text-main);
        min-height: 100vh;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: var(--bg-sidebar) !important;
        border-right: 1px solid var(--glass-border) !important;
    }
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div {
        color: var(--text-main) !important;
    }

    /* Hero */
    .hero-wrap {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 2.5rem 0 1rem;
        gap: 0.5rem;
    }
    .hero-avatar {
        width: 80px; height: 80px;
        background: radial-gradient(circle at 35% 35%, #b2f5e8, #00c9a7 60%, #007a63);
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 2.2rem;
        box-shadow: 0 0 30px rgba(0,201,167,0.5), 0 0 60px rgba(0,201,167,0.2);
        margin-bottom: 0.5rem;
        animation: float 3s ease-in-out infinite;
    }
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-8px); }
    }
    .hero-title {
        font-size: 2.4rem;
        font-weight: 800;
        color: var(--text-main);
        letter-spacing: -1px;
        text-align: center;
    }
    .hero-title span {
        color: var(--teal);
    }
    .hero-sub {
        color: var(--text-muted);
        font-size: 0.95rem;
        font-weight: 400;
        text-align: center;
    }

    /* Glass card */
    .glass-card {
        background: var(--glass);
        border: 1px solid var(--glass-border);
        border-radius: 16px;
        padding: 1.2rem;
        backdrop-filter: blur(10px);
        margin: 0.5rem 0;
    }

    /* Chat bubbles */
    .bubble-wrap-user {
        display: flex;
        justify-content: flex-end;
        margin: 0.6rem 0;
        padding-left: 20%;
    }
    .bubble-wrap-bot {
        display: flex;
        justify-content: flex-start;
        margin: 0.6rem 0;
        padding-right: 20%;
        gap: 10px;
        align-items: flex-start;
    }
    .bot-icon {
        width: 34px; height: 34px; min-width: 34px;
        background: radial-gradient(circle at 35% 35%, #b2f5e8, #00c9a7);
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 1rem;
        box-shadow: 0 0 12px rgba(0,201,167,0.4);
        margin-top: 4px;
    }
    .bubble-user {
        background: var(--teal);
        color: #031a14;
        border-radius: 20px 20px 4px 20px;
        padding: 0.85rem 1.2rem;
        font-size: 0.92rem;
        font-weight: 500;
        line-height: 1.6;
        box-shadow: 0 4px 20px rgba(0,201,167,0.3);
        max-width: 100%;
    }
    .bubble-bot {
        background: var(--bot-bubble);
        border: 1px solid var(--glass-border);
        color: var(--text-main);
        border-radius: 20px 20px 20px 4px;
        padding: 0.85rem 1.2rem;
        font-size: 0.92rem;
        line-height: 1.6;
        backdrop-filter: blur(10px);
        max-width: 100%;
    }
    .bubble-label-user {
        font-size: 0.7rem;
        color: var(--teal);
        font-weight: 700;
        text-align: right;
        margin-bottom: 3px;
        padding-right: 4px;
        letter-spacing: 0.5px;
    }
    .bubble-label-bot {
        font-size: 0.7rem;
        color: var(--teal);
        font-weight: 700;
        margin-bottom: 3px;
        padding-left: 4px;
        letter-spacing: 0.5px;
    }

    /* Source card */
    .source-card {
        background: rgba(0,201,167,0.06);
        border: 1px solid rgba(0,201,167,0.2);
        border-left: 3px solid var(--teal);
        border-radius: 8px;
        padding: 0.6rem 1rem;
        margin: 0.3rem 0;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        color: var(--text-muted);
    }

    /* Stat cards */
    .stat-row {
        display: flex;
        gap: 10px;
        margin-top: 0.8rem;
    }
    .stat-card {
        flex: 1;
        background: var(--glass);
        border: 1px solid var(--glass-border);
        border-radius: 12px;
        padding: 0.8rem;
        text-align: center;
    }
    .stat-val {
        font-size: 1.6rem;
        font-weight: 800;
        color: var(--teal);
    }
    .stat-lbl {
        font-size: 0.72rem;
        color: var(--text-muted);
        margin-top: 2px;
        font-weight: 500;
    }

    /* Input */
    .stTextInput > div > div > input {
        background: #0d2a20 !important;
        border: 1.5px solid rgba(0,201,167,0.3) !important;
        color: #e8f4f0 !important;
        -webkit-text-fill-color: #e8f4f0 !important;
        caret-color: #00c9a7 !important;
        border-radius: 14px !important;
        font-family: 'Sora', sans-serif !important;
        font-size: 0.92rem !important;
        padding: 0.75rem 1rem !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: var(--teal) !important;
        box-shadow: 0 0 0 3px rgba(0,201,167,0.15) !important;
    }
    .stTextInput > div > div > input::placeholder {
        color: #4a6e62 !important;
        -webkit-text-fill-color: #4a6e62 !important;
    }

    /* Buttons */
    .stButton > button {
        background: var(--glass) !important;
        color: var(--text-main) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 12px !important;
        font-family: 'Sora', sans-serif !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        background: var(--teal-soft) !important;
        border-color: var(--teal) !important;
        color: var(--teal) !important;
        box-shadow: var(--glow) !important;
        transform: translateY(-1px) !important;
    }

    /* Primary button */
    .primary-btn > button {
        background: var(--teal) !important;
        color: #031a14 !important;
        border: none !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 20px rgba(0,201,167,0.4) !important;
    }
    .primary-btn > button:hover {
        background: var(--teal-dark) !important;
        color: #031a14 !important;
        box-shadow: 0 6px 24px rgba(0,201,167,0.5) !important;
    }

    /* Indexed badge */
    .indexed-badge {
        background: rgba(0,201,167,0.15);
        color: var(--teal);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 700;
        border: 1px solid rgba(0,201,167,0.3);
        letter-spacing: 0.3px;
    }

    /* Suggestion chips */
    .chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        justify-content: center;
        margin: 1rem 0;
    }

    /* Empty state */
    .empty-state {
        text-align: center;
        padding: 3rem 1rem;
        color: var(--text-muted);
    }
    .empty-icon { font-size: 3.5rem; margin-bottom: 1rem; }
    .empty-title { font-size: 1.1rem; font-weight: 600; color: var(--text-main); margin-bottom: 0.4rem; }
    .empty-sub { font-size: 0.88rem; color: var(--text-muted); }

    /* Badges */
    .badge {
        display: inline-block; padding: 2px 8px;
        border-radius: 20px; font-size: 0.72rem; font-weight: 700; margin: 2px;
    }
    .badge-py { background: rgba(0,201,167,0.15); color: var(--teal); }
    .badge-ja { background: rgba(255,200,80,0.15); color: #ffc850; }
    .badge-ts { background: rgba(80,160,255,0.15); color: #50a0ff; }

    /* Divider */
    hr { border-color: var(--glass-border) !important; opacity: 0.5; }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 4px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: var(--teal-dark); border-radius: 2px; }

    /* Hide streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }

    /* Expander */
    details { background: var(--glass) !important; border-radius: 10px !important; border: 1px solid var(--glass-border) !important; }
    summary { color: var(--text-muted) !important; font-size: 0.85rem !important; }
</style>
""", unsafe_allow_html=True)


# ─── Session State ─────────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "indexed_repo" not in st.session_state:
    st.session_state.indexed_repo = None
if "index_stats" not in st.session_state:
    st.session_state.index_stats = {}


# ─── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:10px; padding: 0.5rem 0 1rem;">
        <div style="width:36px;height:36px;background:radial-gradient(circle at 35% 35%,#b2f5e8,#00c9a7);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:1.1rem;box-shadow:0 0 12px rgba(0,201,167,0.5);">🤖</div>
        <div>
            <div style="font-weight:700;font-size:1rem;color:#e8f4f0;">CodeChat</div>
            <div style="font-size:0.72rem;color:#00c9a7;">Codebase Q&A Agent</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    api_key = st.text_input(
    "🔑 Groq API Key",
    type="password",
    placeholder="gsk_..."
)
    if api_key:
        os.environ["GROQ_API_KEY"] = api_key

    st.markdown("---")
    st.markdown('<div style="color:#7a9e92;font-size:0.8rem;font-weight:600;margin-bottom:0.5rem;">📁 INDEX A REPOSITORY</div>', unsafe_allow_html=True)

    repo_url = st.text_input(
        "GitHub Repo URL",
        placeholder="https://github.com/tiangolo/fastapi",
        label_visibility="collapsed"
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
        index_btn = st.button("⚡ Index", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        clear_btn = st.button("🗑️ Clear", use_container_width=True)

    if clear_btn:
        st.session_state.chat_history = []
        st.session_state.indexed_repo = None
        st.session_state.index_stats = {}
        st.rerun()

    if st.session_state.indexed_repo:
        stats = st.session_state.index_stats
        st.markdown(f"""
        <div style="margin-top:1rem;">
            <span class="indexed-badge">✅ Indexed</span>
            <div style="color:#4a6e62;font-size:0.75rem;margin-top:0.5rem;word-break:break-all;line-height:1.4;">
                {st.session_state.indexed_repo}
            </div>
        </div>
        """, unsafe_allow_html=True)

        if stats:
            st.markdown(f"""
            <div class="stat-row">
                <div class="stat-card">
                    <div class="stat-val">{stats.get('total_chunks', 0)}</div>
                    <div class="stat-lbl">Chunks</div>
                </div>
                <div class="stat-card">
                    <div class="stat-val">{stats.get('total_files', 0)}</div>
                    <div class="stat-lbl">Files</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div style="color:#7a9e92;font-size:0.8rem;font-weight:600;margin-bottom:0.5rem;">🚀 SAMPLE REPOS</div>', unsafe_allow_html=True)

    sample_repos = {
        "⚡ FastAPI": "https://github.com/tiangolo/fastapi",
        "🧪 Flask": "https://github.com/pallets/flask",
        "🔗 LangChain": "https://github.com/langchain-ai/langchain",
        "⚛️ React": "https://github.com/facebook/react",
    }
    for name, url in sample_repos.items():
        if st.button(name, use_container_width=True, key=f"sample_{name}"):
            st.session_state["prefill_url"] = url
            st.rerun()

    if st.session_state.indexed_repo:
        st.markdown("---")
        st.markdown('<div style="color:#7a9e92;font-size:0.8rem;font-weight:600;margin-bottom:0.5rem;">🧪 EVALUATION</div>', unsafe_allow_html=True)
        if st.button("Run RAG Eval", use_container_width=True):
            st.session_state["run_eval"] = True
            st.rerun()


# ─── Index Repo Logic ──────────────────────────────────────────────────────────
if index_btn and repo_url:
    if not os.getenv("GROQ_API_KEY"):
        st.error("Please enter your Groq API Key in the sidebar!")
    else:
        with st.status("🚀 Indexing repository...", expanded=True) as status:
            try:
                from src.ingestion.clone_repo import clone_repo, collect_files
                from src.ingestion.chunk_code import chunk_all_files
                from src.ingestion.embed_store import embed_and_store, get_collection_stats

                st.write("📥 Cloning repository...")
                repo_path = clone_repo(repo_url, "./data/repo")

                st.write("📁 Collecting source files...")
                files = collect_files(repo_path)

                if not files:
                    st.error("No supported source files found!")
                    st.stop()

                st.write(f"🔪 Chunking {len(files)} files...")
                chunks = chunk_all_files(files)

                st.write(f"🔢 Embedding {len(chunks)} chunks...")
                embed_and_store(chunks, reset=True)

                stats = get_collection_stats()
                stats["total_files"] = len(files)

                st.session_state.indexed_repo = repo_url
                st.session_state.index_stats = stats
                st.session_state.chat_history = []

                status.update(label="✅ Done! Repo indexed successfully.", state="complete")
                st.rerun()

            except Exception as e:
                status.update(label=f"❌ Error: {e}", state="error")
                st.error(f"Indexing failed: {e}")


# ─── Main Area ──────────────────────────────────────────────────────────────────
if not st.session_state.indexed_repo:
    # Landing / empty state
    st.markdown("""
    <div class="hero-wrap">
        <div class="hero-avatar">🤖</div>
        <div class="hero-title">Ask your <span>codebase</span><br>anything.</div>
        <div class="hero-sub">Index any GitHub repo and chat with it in plain English</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="empty-state" style="padding-top:1.5rem;">
        <div style="display:flex; justify-content:center; gap:2rem; flex-wrap:wrap; margin-bottom:2rem;">
            <div class="glass-card" style="min-width:160px; text-align:center;">
                <div style="font-size:1.5rem;">🐍</div>
                <div style="font-size:0.85rem; font-weight:600; color:#e8f4f0; margin-top:6px;">Python</div>
                <div style="font-size:0.75rem; color:#7a9e92;">AST chunking</div>
            </div>
            <div class="glass-card" style="min-width:160px; text-align:center;">
                <div style="font-size:1.5rem;">⚡</div>
                <div style="font-size:0.85rem; font-weight:600; color:#e8f4f0; margin-top:6px;">JavaScript</div>
                <div style="font-size:0.75rem; color:#7a9e92;">Smart parsing</div>
            </div>
            <div class="glass-card" style="min-width:160px; text-align:center;">
                <div style="font-size:1.5rem;">☕</div>
                <div style="font-size:0.85rem; font-weight:600; color:#e8f4f0; margin-top:6px;">Java</div>
                <div style="font-size:0.75rem; color:#7a9e92;">Method chunking</div>
            </div>
        </div>
        <div style="color:#4a6e62; font-size:0.88rem;">👈 Paste a GitHub URL in the sidebar to get started</div>
    </div>
    """, unsafe_allow_html=True)

else:
    # Hero (compact when indexed)
    st.markdown("""
    <div style="text-align:center; padding: 1.2rem 0 0.5rem;">
        <div style="font-size:1.5rem; font-weight:800; color:#e8f4f0; letter-spacing:-0.5px;">
            🤖 CodeChat
        </div>
        <div style="font-size:0.85rem; color:#7a9e92; margin-top:2px;">Ask anything about the indexed codebase</div>
    </div>
    """, unsafe_allow_html=True)

    # Suggestion chips if no chat yet
    if not st.session_state.chat_history:
        st.markdown('<div style="text-align:center;color:#4a6e62;font-size:0.8rem;font-weight:600;margin:0.5rem 0 0.3rem;letter-spacing:0.5px;">TRY ASKING</div>', unsafe_allow_html=True)
        suggestions = [
            "How does authentication work?",
            "Where is the entry point?",
            "How are errors handled?",
            "Where is the database connection?",
        ]
        cols = st.columns(2)
        for i, s in enumerate(suggestions):
            with cols[i % 2]:
                if st.button(f"💬 {s}", use_container_width=True, key=f"sug_{i}"):
                    st.session_state["prefill_question"] = s
                    st.rerun()

    # Chat messages
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class="bubble-wrap-user">
                <div>
                    <div class="bubble-label-user">YOU</div>
                    <div class="bubble-user">{msg["content"]}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="bubble-wrap-bot">
                <div class="bot-icon">🤖</div>
                <div>
                    <div class="bubble-label-bot">CODECHAT</div>
                    <div class="bubble-bot">{msg["content"]}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if msg.get("sources"):
                with st.expander(f"📁 {len(msg['sources'])} source chunks used", expanded=False):
                    for src in msg["sources"][:4]:
                        lang = src["language"]
                        badge_class = "badge-py" if lang == "python" else "badge-ja" if lang == "java" else "badge-ts"
                        st.markdown(f"""
                        <div class="source-card">
                            <span class="badge {badge_class}">{lang}</span>
                            📄 <b>{src['file']}</b> · lines {src['start_line']}-{src['end_line']}
                            · <b>{src['name']}</b> · relevance: <b>{src['relevance_score']}</b>
                        </div>
                        """, unsafe_allow_html=True)
                        with st.expander(f"View: {src['name']}", expanded=False):
                            st.code(src["content"], language=src["language"])

    # Input area
    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
    prefill = st.session_state.pop("prefill_question", "")
    question = st.text_input(
        "question",
        value=prefill,
        placeholder="Ask anything about the codebase...",
        label_visibility="collapsed",
        key="question_input"
    )

    col1, col2, col3 = st.columns([5, 1, 1])
    with col2:
        st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
        ask_btn = st.button("Ask 🚀", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with col3:
        clear_chat = st.button("Clear", use_container_width=True)

    if clear_chat:
        st.session_state.chat_history = []
        st.rerun()

    if ask_btn and question:
        if not os.getenv("GROQ_API_KEY"):
            st.error("Please enter your Groq API Key in the sidebar!")
        else:
            st.session_state.chat_history.append({"role": "user", "content": question})
            with st.spinner(""):
                try:
                    from src.generation.answer import answer_question
                    history = [
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.chat_history[-6:]
                        if m["role"] in ("user", "assistant")
                    ]
                    result = answer_question(question, chat_history=history)
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": result["answer"],
                        "sources": result["sources"],
                        "tokens": result["tokens_used"],
                    })
                except Exception as e:
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": f"❌ Error: {e}. Make sure your API key is set and a repo is indexed.",
                        "sources": [],
                    })
            st.rerun()


# ─── Evaluation ─────────────────────────────────────────────────────────────────
if st.session_state.get("run_eval"):
    st.session_state.pop("run_eval")
    st.markdown("---")
    st.markdown('<div style="font-size:1.2rem;font-weight:700;color:#e8f4f0;margin-bottom:1rem;">🧪 RAG Evaluation</div>', unsafe_allow_html=True)
    with st.spinner("Running evaluation..."):
        try:
            from src.evaluation.ragas_eval import run_simple_evaluation
            eval_results = run_simple_evaluation()
            summary = eval_results["summary"]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Avg Relevance", f"{summary['avg_relevance_score']:.2f}")
            c2.metric("Avg Sources", f"{summary['avg_sources_retrieved']:.1f}")
            c3.metric("File Ref Rate", f"{summary['file_reference_rate']*100:.0f}%")
            c4.metric("Avg Tokens", summary['avg_tokens_per_query'])
            for r in eval_results["results"]:
                with st.expander(f"❓ {r['question'][:80]}..."):
                    if "error" in r:
                        st.error(r["error"])
                    else:
                        st.markdown(f"**Top Source:** `{r['top_source']}`")
                        st.markdown(f"**Relevance:** {r['top_relevance']}")
                        st.markdown(f"**Preview:** {r['answer_preview']}")
        except Exception as e:
            st.error(f"Evaluation failed: {e}")