"""
backend.py — Agent logic, state machine, config management
Single-agent with Groq + tools
"""
import json
import random
import uuid
from datetime import datetime
from enum import Enum
from pathlib import Path

import requests

import database as db
import tools as T

# ── Config ────────────────────────────────────────────────────────────────────
MAX_STEPS = 10
CONFIG_DIR = Path("data/configs")
MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are a research agent. Given a goal:
1. Search for information using web_search
2. Extract keywords from search results using keyword_extractor
3. Save important findings using doc_store
4. Search existing docs if needed using doc_search
5. Summarize documents using summarize_document if needed
6. Use mark_task_done after completing each sub-task
7. When ALL tasks are done, say GOAL_COMPLETE on its own line.

Be methodical. Complete 2-3 tasks per goal. Always use mark_task_done before GOAL_COMPLETE."""

# ── State Machine ─────────────────────────────────────────────────────────────
class State(str, Enum):
    IDLE       = "IDLE"
    PLANNING   = "PLANNING"
    EXECUTING  = "EXECUTING"
    VALIDATING = "VALIDATING"
    DONE       = "DONE"
    ERROR      = "ERROR"

VALID_TRANSITIONS: dict[State, list[State]] = {
    State.IDLE:       [State.PLANNING],
    State.PLANNING:   [State.EXECUTING, State.ERROR],
    State.EXECUTING:  [State.EXECUTING, State.VALIDATING, State.ERROR],
    State.VALIDATING: [State.DONE, State.EXECUTING, State.ERROR],
    State.DONE:       [State.IDLE],
    State.ERROR:      [State.IDLE],
}

STATE_COLOR = {
    State.IDLE: "⚪", State.PLANNING: "🟡", State.EXECUTING: "🔵",
    State.VALIDATING: "🟠", State.DONE: "🟢", State.ERROR: "🔴",
}


# ── Config management ─────────────────────────────────────────────────────────

def save_config(run_id: str, goal: str, seed: int, scenario: str) -> Path:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    cfg = {
        "run_id": run_id,
        "goal": goal,
        "seed": seed,
        "scenario": scenario,
        "model": MODEL,
        "max_steps": MAX_STEPS,
        "created_at": datetime.now().isoformat(),
    }
    path = CONFIG_DIR / f"{run_id}.json"
    path.write_text(json.dumps(cfg, indent=2))
    return path


def load_config(run_id: str) -> dict | None:
    path = CONFIG_DIR / f"{run_id}.json"
    return json.loads(path.read_text()) if path.exists() else None


# ── Agent session state (in-memory for current run, persisted to DB) ──────────

class AgentSession:
    """Holds the current run state. Syncs to DB on each update."""

    def __init__(self):
        self.run_id: str | None = None
        self.state: State = State.IDLE
        self.goal: str = ""
        self.seed: int = 42
        self.scenario: str = "normal"
        self.steps: int = 0
        self.tool_calls: int = 0
        self.log: list[dict] = []
        self.state_history: list[dict] = []
        self._stop_requested: bool = False

    def reset(self):
        self.__init__()

    def request_stop(self):
        self._stop_requested = True

    def transition(self, new_state: State):
        old = self.state
        self.state = new_state
        entry = {"from_state": old, "to_state": new_state, "ts": datetime.now().strftime("%H:%M:%S")}
        self.state_history.append(entry)
        if self.run_id:
            db.add_state_transition(self.run_id, old, new_state)
            db.update_run(self.run_id, state=new_state)

    def log_entry(self, role: str, content: str,
                  tool_name: str = None, tool_input: dict = None, tool_output: str = None):
        entry = {
            "ts": datetime.now().strftime("%H:%M:%S"),
            "role": role, "content": content,
            "tool_name": tool_name, "tool_input": tool_input, "tool_output": tool_output,
        }
        self.log.append(entry)
        if self.run_id:
            db.add_log(self.run_id, role, content, tool_name, tool_input,
                       json.dumps(tool_output) if isinstance(tool_output, dict) else tool_output)


# ── Main agent runner ─────────────────────────────────────────────────────────

def run_agent(session: AgentSession, api_key: str) -> AgentSession:
    """Run the full agentic loop. Mutates and returns session."""
    db.init_db()

    # Validate API key
    if not api_key or not api_key.strip():
        session.transition(State.ERROR)
        session.log_entry("error", "❌ API key is missing or empty. Please enter your Groq API key in the sidebar.")
        return session

    # Setup
    session.run_id = str(uuid.uuid4())[:8]
    session._stop_requested = False
    save_config(session.run_id, session.goal, session.seed, session.scenario)
    db.create_run(session.run_id, session.goal, session.seed, session.scenario)

    session.log_entry("system",
        f"Run ID: {session.run_id} | Seed: {session.seed} | "
        f"Scenario: {session.scenario} | Goal: {session.goal}")
    session.transition(State.PLANNING)

    client = {"api_key": api_key, "base_url": "https://api.groq.com/openai/v1"}
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": f"Goal: {session.goal}"}]

    while session.steps < MAX_STEPS:
        # Human override check
        if session._stop_requested:
            session.log_entry("system", "⛔ Stopped by user (human override)")
            session.transition(State.ERROR)
            db.update_run(session.run_id, finished_at=datetime.now().isoformat())
            return session

        session.steps += 1
        db.update_run(session.run_id, steps=session.steps)

        try:
            if not client['api_key'] or not client['api_key'].strip():
                raise ValueError("API key is empty or invalid")
            
            response = requests.post(
                f"{client['base_url']}/chat/completions",
                headers={
                    "Authorization": f"Bearer {client['api_key'].strip()}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": MODEL,
                    "messages": messages,
                    "tools": T.OPENAI_TOOLS,
                    "tool_choice": "auto",
                    "temperature": 0,
                },
                timeout=30
            )
            
            if response.status_code == 401:
                raise ValueError("Unauthorized: Invalid or expired Groq API key. Please check your API key in the sidebar.")
            elif response.status_code == 429:
                raise ValueError("Rate limit exceeded: Too many requests to Groq API. Please wait and try again.")
            
            response.raise_for_status()
            data = response.json()
            message = data["choices"][0]["message"]
        except requests.exceptions.Timeout:
            session.transition(State.ERROR)
            session.log_entry("error", "LLM request timed out after 30 seconds")
            db.update_run(session.run_id, finished_at=datetime.now().isoformat())
            return session
        except Exception as e:
            session.transition(State.ERROR)
            error_msg = str(e)
            if "401" in error_msg or "Unauthorized" in error_msg:
                error_msg = "❌ Invalid API key. Please verify your Groq API key in the sidebar."
            session.log_entry("error", f"LLM error: {error_msg}")
            db.update_run(session.run_id, finished_at=datetime.now().isoformat())
            return session


        # Log assistant response
        if message.get("content"):
            session.log_entry("agent", message["content"])
            if "GOAL_COMPLETE" in message["content"]:
                session.transition(State.VALIDATING)
                session.transition(State.DONE)
                db.update_run(session.run_id,
                              tool_calls=session.tool_calls,
                              finished_at=datetime.now().isoformat())
                # Save keywords from this run to DB
                kw_entries = db.get_keywords_for_run(session.run_id)
                return session

        # Handle tool calls
        if message.get("tool_calls"):
            session.transition(State.EXECUTING)
            tool_messages = []
            for tool_call in message["tool_calls"]:
                function = tool_call["function"]
                name = function["name"]
                raw_input = json.loads(function["arguments"])

                # Dispatch with allowlist + timeout + validation
                result = T.dispatch_tool(
                    name=name,
                    raw_input=raw_input,
                    seed=session.seed + session.steps,
                    run_id=session.run_id,
                    scenario=session.scenario,
                    api_key=client['api_key'],
                )

                session.tool_calls += 1
                db.update_run(session.run_id, tool_calls=session.tool_calls)

                # Save keywords to DB if tool was keyword_extractor
                if name == "keyword_extractor" and "keywords" in result:
                    db.save_keywords(session.run_id, result["keywords"],
                                     query=raw_input.get("text", "")[:100])

                # Log with full I/O
                session.log_entry(
                    "tool", f"Called {name}",
                    tool_name=name,
                    tool_input=raw_input,
                    tool_output=result,
                )

                # Add tool message
                tool_messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": json.dumps(result)
                })

            # Append assistant message and tool results to history
            messages.append({
                "role": "assistant",
                "content": message.get("content"),
                "tool_calls": message.get("tool_calls")
            })
            messages.extend(tool_messages)
        else:
            # No tool calls, just append assistant message
            messages.append({
                "role": "assistant",
                "content": message.get("content")
            })


    session.transition(State.DONE)
    db.update_run(session.run_id, tool_calls=session.tool_calls,
                  finished_at=datetime.now().isoformat())
    return session
