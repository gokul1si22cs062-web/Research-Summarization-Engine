"""
app.py — Streamlit UI
Tabs: Run Agent | Architecture | Doc Store | Run History
"""
import streamlit as st
import json
from datetime import datetime
import requests

import database as db
from backend import (
    AgentSession, State, STATE_COLOR, VALID_TRANSITIONS,
    run_agent, load_config,
)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Research Agent",
    layout="wide",
    page_icon="🔬",
    initial_sidebar_state="expanded",
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .tab-header {
        font-size: 1.8rem;
        font-weight: bold;
        color: #2ca02c;
        margin-bottom: 1rem;
    }
    .sidebar-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #ff7f0e;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .state-indicator {
        display: inline-block;
        padding: 0.2rem 0.5rem;
        border-radius: 0.3rem;
        font-weight: bold;
        color: white;
    }
    .idle { background-color: #cccccc; }
    .planning { background-color: #ffeb3b; color: black; }
    .executing { background-color: #2196f3; }
    .validating { background-color: #ff9800; }
    .done { background-color: #4caf50; }
    .error { background-color: #f44336; }
</style>
""", unsafe_allow_html=True)

db.init_db()

# ── Session init ──────────────────────────────────────────────────────────────
if "session" not in st.session_state:
    st.session_state.session = AgentSession()

sess: AgentSession = st.session_state.session

# ── Sidebar — API Key + Controls ──────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-header">🔬 Research Agent</div>', unsafe_allow_html=True)
    st.caption("Single-agent · Groq · SQLite")
    st.divider()

    # API Key input with better styling
    with st.container():
        st.markdown("**🔑 API Key**")
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="Enter your API key...",
            key="api_key",
            help="Get your free API key from https://console.groq.com/keys"
        )
        if api_key:
            st.success(f"✅ API key configured ({len(api_key)} chars)")
        else:
            st.warning("⚠️ API key not set. Get one from https://console.groq.com/keys")
    st.divider()

    # Current state display with custom styling
    st.markdown("**📊 Current State**")
    current_state = sess.state.value
    state_class = current_state.lower()
    st.markdown(f'<div class="state-indicator {state_class}">{STATE_COLOR[sess.state]} {current_state}</div>', unsafe_allow_html=True)

    # State machine visualization
    st.markdown("**🔄 State Machine**")
    for state in State:
        icon = STATE_COLOR[state]
        is_current = state == sess.state
        label = f"**{state.value}**" if is_current else state.value
        arrow = " ← Current" if is_current else ""
        st.markdown(f"{icon} {label}{arrow}")

    st.divider()

    # Live metrics in a nicer layout
    st.markdown("**📈 Live Metrics**")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Steps", sess.steps)
    with col2:
        st.metric("Tool Calls", sess.tool_calls)

    st.caption(f"Run ID: `{sess.run_id or 'None'}`")

    st.divider()

    # Control buttons
    st.markdown("**🎛️ Controls**")
    if st.button("⛔ Stop Run", use_container_width=True,
                 disabled=sess.state not in [State.PLANNING, State.EXECUTING],
                 help="Stop the current agent run"):
        sess.request_stop()
        st.success("Stop requested...")

    if st.button("🔄 Reset", use_container_width=True,
                 help="Reset the session to start fresh"):
        st.session_state.session = AgentSession()
        st.rerun()

# ── Tabs ──────────────────────────────────────────────────────────────────────
st.markdown('<div class="main-header">🤖 AI Research Agent</div>', unsafe_allow_html=True)
st.markdown("An intelligent agent that researches topics, extracts keywords, and manages documents using Groq's fast LLMs.")

tab_run, tab_arch, tab_summarize, tab_docs, tab_history = st.tabs(
    ["▶ **Run Agent**", "🗺 **Architecture**", "📄 **Summarizer**", "📚 **Doc Store**", "📋 **Run History**"]
)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Run Agent
# ══════════════════════════════════════════════════════════════════════════════
with tab_run:
    st.header("Run Agent")

    # ── Config inputs ──────────────────────────────────────────────────────────
    col_g, col_s, col_sc = st.columns([4, 1, 1])
    with col_g:
        goal = st.text_input(
            "Goal",
            placeholder="e.g. Research Python async patterns and write a summary",
            value="Research Python async programming patterns",
        )
    with col_s:
        seed = st.number_input("Seed", value=42, step=1)
    with col_sc:
        scenario = st.selectbox("Scenario", ["normal", "failure"])

    run_btn = st.button(
        "▶ Run Agent", type="primary",
        disabled=(sess.state not in [State.IDLE, State.DONE, State.ERROR] or not api_key),
        use_container_width=True,
    )

    if not api_key:
        st.warning("Enter your Groq API Key in the sidebar to run.")

    # ── Trigger run ────────────────────────────────────────────────────────────
    if run_btn and goal and api_key:
        sess.reset()
        sess.goal = goal
        sess.seed = int(seed)
        sess.scenario = scenario
        run_agent(sess, api_key)
        st.rerun()

    # ── Transcript ─────────────────────────────────────────────────────────────
    st.subheader("Transcript")

    if not sess.log:
        st.info("Configure a goal above and click **Run Agent** to start.")
    else:
        for entry in sess.log:
            role = entry["role"]
            if role == "system":
                st.caption(f"🔧 `{entry['ts']}` — {entry['content']}")

            elif role == "agent":
                with st.chat_message("assistant"):
                    st.markdown(entry["content"])

            elif role == "tool":
                ti = entry.get("tool_input") or {}
                to = entry.get("tool_output") or {}
                color = "🟢" if "error" not in str(to) else "🔴"
                with st.expander(
                    f"{color} `{entry['tool_name']}` @ {entry['ts']}", expanded=False
                ):
                    col_i, col_o = st.columns(2)
                    with col_i:
                        st.caption("**Input**")
                        st.json(ti)
                    with col_o:
                        st.caption("**Output**")
                        st.json(to)

            elif role == "error":
                st.error(f"❌ {entry['content']}")

    # ── State transition history ───────────────────────────────────────────────
    if sess.state_history:
        st.subheader("State Transitions")
        cols = st.columns(len(sess.state_history))
        for i, h in enumerate(sess.state_history):
            with cols[i]:
                to_val = h.get("to_state", "")
                st.markdown(
                    f"<div style='text-align:center;font-size:11px;'>"
                    f"{STATE_COLOR.get(to_val, '⚪')}<br>"
                    f"<b>{to_val}</b><br>"
                    f"<span style='color:gray'>{h['ts']}</span></div>",
                    unsafe_allow_html=True,
                )

    # ── Keywords extracted this run ────────────────────────────────────────────
    if sess.run_id:
        kws = db.get_keywords_for_run(sess.run_id)
        if kws:
            st.subheader("Keywords Extracted This Run")
            for k in kws:
                st.markdown(
                    " ".join(f"`{w}`" for w in k["keywords"])
                )

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Architecture
# ══════════════════════════════════════════════════════════════════════════════
with tab_arch:
    st.header("Architecture & State Machine")

    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("System Architecture")
        st.markdown("""
```
┌─────────────────────────────────────────┐
│              Streamlit UI               │
│  (app.py — tabs, transcript, metrics)   │
└──────────────────┬──────────────────────┘
                   │
┌──────────────────▼──────────────────────┐
│             Backend (backend.py)        │
│  AgentSession · State Machine · Config  │
│  Groq API (llama-3.3-70b-versatile)     │
└────────┬──────────────┬─────────────────┘
         │              │
┌────────▼──────┐  ┌────▼────────────────┐
│  Tools        │  │  Database           │
│  (tools.py)   │  │  (database.py)      │
│               │  │  SQLite agent.db    │
│ • web_search  │  │                     │
│ • keyword_    │  │ • runs              │
│   extractor   │  │ • logs              │
│ • doc_store   │  │ • state_history     │
│ • doc_search  │  │ • documents         │
│ • mark_task_  │  │ • keywords          │
│   done        │  │                     │
└───────────────┘  └─────────────────────┘
```
""")

        st.subheader("Guardrails")
        guardrails = {
            "Tool Allowlist": "Only 5 approved tools can be called",
            "Max Steps": f"Hard cap at {10} steps per run",
            "Tool Timeout": "8s timeout per tool call (SIGALRM)",
            "Schema Validation": "Pydantic validates all tool I/O",
            "Human Override": "Stop button sends stop signal mid-run",
            "Output Constraints": "Field-level min/max length on all inputs",
        }
        for k, v in guardrails.items():
            st.markdown(f"✅ **{k}** — {v}")

    with col_b:
        st.subheader("State Machine")
        st.markdown("""
```
         ┌─────────┐
    ┌───▶│  IDLE   │◀──────────────┐
    │    └────┬────┘               │
    │         │ start              │
    │    ┌────▼────────┐           │
    │    │  PLANNING   │           │
    │    └────┬────────┘           │
    │         │ first tool call    │
    │    ┌────▼────────┐           │
    │    │  EXECUTING  │◀──┐       │
    │    └────┬────────┘   │       │
    │         │            │       │
    │         │ more tools │       │
    │         └────────────┘       │
    │         │ GOAL_COMPLETE      │
    │    ┌────▼────────┐           │
    │    │  VALIDATING │           │
    │    └────┬────────┘           │
    │         │                    │
    │    ┌────▼────┐  ┌─────────┐  │
    │    │  DONE   │  │  ERROR  │──┘
    │    └─────────┘  └─────────┘
    │         │
    └─────────┘ (reset)
```
""")
        st.subheader("Tool Schemas (Pydantic)")
        tools_info = {
            "web_search": {"input": "query: str", "output": "results: list[str]"},
            "keyword_extractor": {"input": "text: str, max_keywords: int=10", "output": "keywords: list[str]"},
            "doc_store": {"input": "title: str, content: str", "output": "doc_id: int"},
            "doc_search": {"input": "query: str", "output": "matches: list[dict]"},
            "mark_task_done": {"input": "task: str, summary: str", "output": "status: str"},
        }
        for name, schema in tools_info.items():
            with st.expander(f"`{name}`"):
                st.caption(f"In: `{schema['input']}`")
                st.caption(f"Out: `{schema['output']}`")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Document Summarizer
# ══════════════════════════════════════════════════════════════════════════════
with tab_summarize:
    st.header("📄 Document Summarizer")
    st.markdown("Upload and summarize PDF or TXT files using Groq AI")

    col_upload, col_display = st.columns([1, 1])
    
    with col_upload:
        st.subheader("Upload Document")
        
        uploaded_file = st.file_uploader(
            "Choose a file (PDF or TXT)",
            type=["pdf", "txt"],
            help="Upload a PDF or TXT file to summarize"
        )
        
        if uploaded_file is not None:
            file_name = uploaded_file.name
            file_type = "pdf" if file_name.endswith(".pdf") else "txt"
            
            # Extract text from file
            file_content = ""
            try:
                if file_type == "pdf":
                    from pypdf import PdfReader
                    pdf_reader = PdfReader(uploaded_file)
                    for page_num in range(len(pdf_reader.pages)):
                        page = pdf_reader.pages[page_num]
                        file_content += page.extract_text() + "\n"
                else:  # txt
                    file_content = uploaded_file.read().decode("utf-8")
                
                if file_content:
                    st.success(f"✅ Loaded {file_type.upper()} file: {file_name}")
                    st.info(f"📊 Content length: {len(file_content)} characters")
                    
                    # Store in session
                    st.session_state.upload_file_name = file_name.replace(".", "_")
                    st.session_state.upload_file_type = file_type
                    st.session_state.upload_file_content = file_content
                    st.session_state.upload_file_ready = True
                else:
                    st.error("❌ Could not extract text from file")
            except Exception as e:
                st.error(f"❌ Error reading file: {str(e)}")
    
    with col_display:
        st.subheader("Summarize Document")
        
        if not api_key:
            st.error("❌ API Key Required")
            st.markdown("""
To summarize documents, you need a Groq API key:
1. Go to https://console.groq.com/keys
2. Create a new API key
3. Copy it and paste in the sidebar
4. Return here and try again
            """)
        elif "upload_file_ready" in st.session_state and st.session_state.upload_file_ready:
            st.info(f"📋 Document ready: {st.session_state.upload_file_name}")
            
            if st.button("🚀 Generate Summary", type="primary", use_container_width=True,
                        disabled=not api_key):
                try:
                    with st.spinner("⏳ Generating summary..."):
                        # Validate API key format
                        if not api_key or len(api_key.strip()) < 10:
                            st.error("❌ Invalid API key format. Please check your API key.")
                            st.stop()
                        
                        # Call the summarize_document tool via Groq API
                        headers = {
                            "Authorization": f"Bearer {api_key.strip()}",
                            "Content-Type": "application/json"
                        }
                        
                        payload = {
                            "model": "llama-3.3-70b-versatile",
                            "messages": [
                                {
                                    "role": "system",
                                    "content": "You are a document summarization expert. Provide clear, concise summaries that capture the main points and key information."
                                },
                                {
                                    "role": "user",
                                    "content": f"Please provide a comprehensive summary of the following {st.session_state.upload_file_type.upper()} document:\n\n{st.session_state.upload_file_content}"
                                }
                            ],
                            "max_tokens": 1000,
                            "temperature": 0.7
                        }
                        
                        response = requests.post(
                            "https://api.groq.com/openai/v1/chat/completions",
                            headers=headers,
                            json=payload,
                            timeout=30
                        )
                        
                        if response.status_code == 401:
                            st.error("❌ **Unauthorized** - Invalid or expired API key. Please verify your Groq API key in the sidebar.")
                            st.stop()
                        elif response.status_code == 429:
                            st.error("❌ **Rate Limited** - Too many requests. Please wait a moment and try again.")
                            st.stop()
                        elif response.status_code != 200:
                            st.error(f"❌ API Error ({response.status_code}): {response.text}")
                            st.stop()
                        
                        result = response.json()
                        summary = result["choices"][0]["message"]["content"]
                        
                        # Save to database
                        word_count = len(st.session_state.upload_file_content.split())
                        summary_length = len(summary.split())
                        
                        summary_id = db.add_summary(
                            st.session_state.upload_file_name,
                            st.session_state.upload_file_type,
                            st.session_state.upload_file_content,
                            summary,
                            word_count,
                            summary_length
                        )
                        
                        st.success(f"✅ Summary generated! (ID: {summary_id})")
                        
                        # Store in session
                        st.session_state.summary_generated = True
                        st.session_state.generated_summary = summary
                        st.session_state.generated_summary_id = summary_id
                except requests.Timeout:
                    st.error("❌ Request timed out. Please try again.")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        else:
            st.info("📤 Upload a document to get started")
    
    # Display generated summary
    if "summary_generated" in st.session_state and st.session_state.summary_generated:
        st.divider()
        st.subheader("📝 Generated Summary")
        
        col_summary, col_stats = st.columns([3, 1])
        
        with col_summary:
            st.markdown(st.session_state.get("generated_summary", ""))
        
        with col_stats:
            if "upload_file_content" in st.session_state:
                word_count = len(st.session_state.upload_file_content.split())
                if "generated_summary" in st.session_state:
                    summary_length = len(st.session_state.generated_summary.split())
                    reduction = round(100 * (1 - summary_length / word_count), 1) if word_count > 0 else 0
                    
                    st.metric("Original Words", word_count)
                    st.metric("Summary Words", summary_length)
                    st.metric("Compression", f"{reduction}%")
    
    # Previous summaries
    st.divider()
    st.subheader("📚 Previous Summaries")
    
    summaries = db.get_all_summaries()
    if summaries:
        search_term = st.text_input("🔍 Search summaries by filename", placeholder="report")
        if search_term:
            summaries = db.search_summaries(search_term)
        
        st.caption(f"{len(summaries)} summary/summaries")
        
        for summary in summaries:
            preview = summary["summary"][:100] + "..." if len(summary["summary"]) > 100 else summary["summary"]
            with st.expander(
                f"📄 {summary['document_title']} ({summary['file_type'].upper()}) "
                f"— {summary['word_count']} words → {summary['summary_length']} words"
            ):
                st.markdown(summary["summary"])
                col_prev1, col_prev2, col_prev3 = st.columns(3)
                with col_prev1:
                    st.caption(f"Created: {summary['created_at'][:16]}")
                with col_prev2:
                    st.caption(f"ID: {summary['summary_id']}")
                with col_prev3:
                    if st.button("🗑 Delete", key=f"del_summary_{summary['summary_id']}"):
                        db.delete_summary(summary["summary_id"])
                        st.rerun()
    else:
        st.info("No summaries yet. Upload a document and generate a summary!")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Document Store
# ══════════════════════════════════════════════════════════════════════════════
with tab_docs:
    st.header("📚 Local Document Store")

    # Search
    search_q = st.text_input("🔍 Search documents", placeholder="python async")
    if search_q:
        results = db.search_documents(search_q)
        st.caption(f"{len(results)} result(s)")
        for doc in results:
            with st.expander(f"📄 [{doc['doc_id']}] {doc['title']} — {doc['created_at'][:16]}"):
                st.write(doc["content"])
                if st.button("🗑 Delete", key=f"del_{doc['doc_id']}"):
                    db.delete_document(doc["doc_id"])
                    st.rerun()
    else:
        docs = db.get_all_documents()
        st.caption(f"{len(docs)} document(s) in store")
        for doc in docs:
            with st.expander(f"📄 [{doc['doc_id']}] {doc['title']} — {doc['created_at'][:16]}"):
                st.write(doc["content"])
                if st.button("🗑 Delete", key=f"del_{doc['doc_id']}"):
                    db.delete_document(doc["doc_id"])
                    st.rerun()

    # Manual add
    st.divider()
    st.subheader("Manually Add Document")
    with st.form("add_doc"):
        d_title = st.text_input("Title")
        d_content = st.text_area("Content", height=100)
        if st.form_submit_button("Add Document"):
            if d_title and d_content:
                doc_id = db.add_document(d_title, d_content)
                st.success(f"Saved as doc #{doc_id}")
                st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — Run History
# ══════════════════════════════════════════════════════════════════════════════
with tab_history:
    st.header("📋 Run History")

    runs = db.get_all_runs()
    if not runs:
        st.info("No runs yet. Run the agent to see history here.")
    else:
        st.caption(f"{len(runs)} total run(s) stored in SQLite")

        for run in runs:
            state_icon = STATE_COLOR.get(run["state"], "⚪")
            with st.expander(
                f"{state_icon} `{run['run_id']}` — {run['goal'][:60]} "
                f"| seed={run['seed']} | {run['created_at'][:16]}"
            ):
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("State", run["state"])
                col2.metric("Steps", run["steps"])
                col3.metric("Tool Calls", run["tool_calls"])
                col4.metric("Scenario", run["scenario"])

                # Load config JSON
                cfg = load_config(run["run_id"])
                if cfg:
                    with st.expander("⚙ config.json"):
                        st.json(cfg)

                # Logs
                logs = db.get_logs(run["run_id"])
                if logs:
                    with st.expander(f"📜 Transcript ({len(logs)} entries)"):
                        for entry in logs:
                            if entry["role"] == "system":
                                st.caption(f"🔧 {entry['content']}")
                            elif entry["role"] == "agent":
                                st.markdown(f"🤖 **Agent**: {entry['content']}")
                            elif entry["role"] == "tool":
                                inp = entry.get("tool_input") or {}
                                out = entry.get("tool_output") or ""
                                st.markdown(f"🛠 `{entry['tool_name']}` ← `{json.dumps(inp)[:80]}`")
                                st.caption(f"   → {str(out)[:120]}")
                            elif entry["role"] == "error":
                                st.error(entry["content"])

                # State history
                sh = db.get_state_history(run["run_id"])
                if sh:
                    st.markdown(" → ".join(
                        f"{STATE_COLOR.get(h['to_state'], '⚪')} **{h['to_state']}**" for h in sh
                    ))

                # Keywords
                kws = db.get_keywords_for_run(run["run_id"])
                if kws:
                    st.caption("Keywords: " + ", ".join(
                        k for entry in kws for k in entry["keywords"]
                    ))
