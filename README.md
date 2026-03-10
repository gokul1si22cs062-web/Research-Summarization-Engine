# Research Agent — Minimal Agentic App

Single-agent research system with local document store, keyword extraction,
state machine, full observability, and SQLite persistence.

To Run the project :
1 . In the terminal where the folder is type in
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```
2.go to your web browser 
3.go to https://console.groq.com/keys
4.login and create an api key copy the key
5.paste the key in the key window at the left side of the panel and press   enter 
and you are set to go


## File Structure

```
agent_app/
├── app.py          # Streamlit UI (4 tabs)
├── backend.py      # Agent loop, state machine, config management
├── tools.py        # All tools — Pydantic schemas, timeouts, allowlist
├── database.py     # SQLite CRUD — runs, logs, docs, keywords
├── requirements.txt
├── .env.example
└── data/
    ├── agent.db    # Auto-created SQLite database
    └── configs/    # Per-run config.json files
```

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

**Important:** Enter your Groq API key in the sidebar. Get one free from https://console.groq.com/keys

See [API_KEY_SETUP.md](API_KEY_SETUP.md) for detailed API key troubleshooting.

## Tools

| Tool | Description |
|---|---|
| `web_search` | Simulated search, deterministic by seed |
| `keyword_extractor` | TF-IDF heuristic keyword extraction |
| `doc_store` | Save documents to SQLite |
| `doc_search` | Full-text keyword search over docs |
| `mark_task_done` | Signals task completion |

## Demo Script (5–7 min)

1. **Architecture tab** — show diagram, state machine, guardrails, tool schemas
2. **Run tab** — goal: "Research Python async patterns", seed=42, scenario=normal → Run
3. Watch state transitions: IDLE → PLANNING → EXECUTING → VALIDATING → DONE
4. Expand tool calls to see JSON input/output
5. Check extracted keywords badge
6. **Run History tab** — see persisted run, expand config.json
7. Re-run with seed=42 → same results (reproducibility)
8. Change scenario to **failure** → web_search times out → ERROR state → graceful handling

## Guardrails

- Tool allowlist: only 5 approved tools
- Max 10 steps per run
- 8s timeout per tool (SIGALRM)
- Pydantic schema validation on all I/O
- Stop button for human override mid-run
