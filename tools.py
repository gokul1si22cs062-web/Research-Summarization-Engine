"""
tools/tools.py — All agent tools with Pydantic validation, timeouts, deterministic simulation
"""
import random
import re
from typing import Any
from pydantic import BaseModel, Field, field_validator
import database as db
import requests

# ── Tool Allowlist ─────────────────────────────────────────────────────────────
ALLOWED_TOOLS = {"web_search", "keyword_extractor", "doc_store", "doc_search", "mark_task_done", "summarize_document"}

# ── Pydantic Schemas ──────────────────────────────────────────────────────────

class WebSearchInput(BaseModel):
    query: str = Field(..., min_length=1, max_length=300, description="Search query")

class WebSearchOutput(BaseModel):
    query: str
    results: list[str]
    source: str = "simulated"

class KeywordInput(BaseModel):
    text: str = Field(..., min_length=5, max_length=5000, description="Text to extract keywords from")
    max_keywords: int = Field(default=10, ge=1, le=30)

class KeywordOutput(BaseModel):
    keywords: list[str]
    count: int

class DocStoreInput(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1, max_length=10000)

class DocStoreOutput(BaseModel):
    doc_id: int
    title: str
    status: str = "saved"

class DocSearchInput(BaseModel):
    query: str = Field(..., min_length=1, max_length=300)

class DocSearchOutput(BaseModel):
    query: str
    matches: list[dict]
    count: int

class MarkDoneInput(BaseModel):
    task: str = Field(..., min_length=1)
    summary: str = Field(..., min_length=1)

class MarkDoneOutput(BaseModel):
    task: str
    summary: str
    status: str = "complete"


class SummarizeDocumentInput(BaseModel):
    file_content: str = Field(..., description="The content of the file (PDF text or TXT)")
    file_type: str = Field(..., description="File type: 'pdf' or 'txt'")
    document_title: str = Field(..., min_length=1, max_length=200, description="Title of the document")


class SummarizeDocumentOutput(BaseModel):
    document_title: str
    file_type: str
    summary: str
    word_count: int
    summary_length: int


# ── Tool Implementations ───────────────────────────────────────────────────────

def web_search(raw_input: dict, seed: int, scenario: str = "normal") -> dict:
    """Simulated web search — deterministic by seed."""
    inp = WebSearchInput(**raw_input)

    # Failure scenario simulation
    if scenario == "failure":
        raise TimeoutError("web_search timed out after 5s (simulated failure)")

    rng = random.Random(seed + hash(inp.query))
    templates = [
        f"Overview of '{inp.query}': Key concepts explained with examples.",
        f"Analysis: '{inp.query}' — expert breakdown and best practices.",
        f"Guide to '{inp.query}': Step-by-step approach with references.",
        f"Research on '{inp.query}': Recent findings and practical takeaways.",
    ]
    results = rng.sample(templates, k=min(3, len(templates)))
    out = WebSearchOutput(query=inp.query, results=results)
    return out.model_dump()


def keyword_extractor(raw_input: dict, seed: int, scenario: str = "normal") -> dict:
    """Extract keywords from text using TF-IDF-style heuristics (no ML needed)."""
    inp = KeywordInput(**raw_input)

    STOPWORDS = {
        "the","a","an","and","or","but","in","on","at","to","for","of","with",
        "is","are","was","were","be","been","have","has","had","do","does","did",
        "this","that","these","those","it","its","we","you","he","she","they",
        "i","my","your","our","their","from","by","as","if","then","than","so",
        "not","no","can","will","would","could","should","may","might","shall",
    }

    text = inp.text.lower()
    # Extract words, remove punctuation
    words = re.findall(r'\b[a-z][a-z0-9_-]{2,}\b', text)
    # Filter stopwords
    words = [w for w in words if w not in STOPWORDS]
    # Count frequency
    freq: dict[str, int] = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    # Sort by frequency, take top N
    sorted_kw = sorted(freq.items(), key=lambda x: -x[1])
    keywords = [w for w, _ in sorted_kw[:inp.max_keywords]]

    out = KeywordOutput(keywords=keywords, count=len(keywords))
    return out.model_dump()


def doc_store(raw_input: dict, seed: int, run_id: str, scenario: str = "normal") -> dict:
    """Save a document to the local SQLite document store."""
    inp = DocStoreInput(**raw_input)
    doc_id = db.add_document(inp.title, inp.content)
    out = DocStoreOutput(doc_id=doc_id, title=inp.title)
    return out.model_dump()


def doc_search(raw_input: dict, seed: int, scenario: str = "normal") -> dict:
    """Search local document store."""
    inp = DocSearchInput(**raw_input)
    matches = db.search_documents(inp.query)
    # Trim content for display
    for m in matches:
        m["content"] = m["content"][:200] + "..." if len(m["content"]) > 200 else m["content"]
    out = DocSearchOutput(query=inp.query, matches=matches, count=len(matches))
    return out.model_dump()


def mark_task_done(raw_input: dict, seed: int, scenario: str = "normal") -> dict:
    """Mark a task as complete."""
    inp = MarkDoneInput(**raw_input)
    out = MarkDoneOutput(task=inp.task, summary=inp.summary)
    return out.model_dump()


def summarize_document(raw_input: dict, seed: int, api_key: str = "", scenario: str = "normal") -> dict:
    """Summarize a PDF or TXT document using Groq API."""
    inp = SummarizeDocumentInput(**raw_input)
    
    if not api_key or not api_key.strip():
        return {"error": "API key is required for document summarization. Please provide a valid Groq API key.", "type": "missing_key"}
    
    try:
        # Prepare the prompt for Groq API
        prompt = f"""Please provide a concise and comprehensive summary of the following {inp.file_type.upper()} document.
The summary should capture the key points, main ideas, and important details.

Document Title: {inp.document_title}

Document Content:
{inp.file_content}

Please provide a clear, well-structured summary."""

        # Call Groq API via HTTP
        headers = {
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "system", "content": "You are a document summarization assistant. Provide clear, concise summaries."},
                {"role": "user", "content": prompt}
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
            return {"error": "Unauthorized: Invalid Groq API key", "type": "auth_error"}
        elif response.status_code == 429:
            return {"error": "Rate limit exceeded. Please wait before trying again.", "type": "rate_limit"}
        elif response.status_code != 200:
            return {"error": f"Groq API error: {response.text}", "type": "api_error"}
        
        result = response.json()
        summary = result["choices"][0]["message"]["content"]
        
        # Calculate word counts
        content_words = len(inp.file_content.split())
        summary_words = len(summary.split())
        
        out = SummarizeDocumentOutput(
            document_title=inp.document_title,
            file_type=inp.file_type,
            summary=summary,
            word_count=content_words,
            summary_length=summary_words
        )
        return out.model_dump()
        
    except requests.Timeout:
        return {"error": "Groq API request timed out after 30 seconds", "type": "timeout"}
    except Exception as e:
        return {"error": f"Summarization error: {str(e)}", "type": "summarization_error"}


# ── Dispatcher ────────────────────────────────────────────────────────────────

import signal
from contextlib import contextmanager

TOOL_TIMEOUT_SECONDS = 8

@contextmanager
def timeout(seconds: int, tool_name: str):
    def handler(signum, frame):
        raise TimeoutError(f"Tool '{tool_name}' timed out after {seconds}s")
    old = signal.signal(signal.SIGALRM, handler)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def dispatch_tool(name: str, raw_input: dict, seed: int,
                  run_id: str = "", scenario: str = "normal", api_key: str = "") -> dict:
    """
    Central dispatcher with:
    - allowlist check
    - timeout enforcement
    - Pydantic validation
    - error wrapping
    """
    if name not in ALLOWED_TOOLS:
        raise ValueError(f"Tool '{name}' is not in the allowed tool list: {ALLOWED_TOOLS}")

    try:
        with timeout(TOOL_TIMEOUT_SECONDS, name):
            if name == "web_search":
                return web_search(raw_input, seed, scenario)
            elif name == "keyword_extractor":
                return keyword_extractor(raw_input, seed, scenario)
            elif name == "doc_store":
                return doc_store(raw_input, seed, run_id, scenario)
            elif name == "doc_search":
                return doc_search(raw_input, seed, scenario)
            elif name == "mark_task_done":
                return mark_task_done(raw_input, seed, scenario)
            elif name == "summarize_document":
                return summarize_document(raw_input, seed, api_key, scenario)
    except TimeoutError as e:
        return {"error": str(e), "type": "timeout"}
    except Exception as e:
        return {"error": str(e), "type": "tool_error"}


# ── OpenAI Tool Declarations ──────────────────────────────────────────────────
# For Groq API (OpenAI compatible)

OPENAI_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for information on a topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "keyword_extractor",
            "description": "Extract the most important keywords from a block of text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Text to extract keywords from"
                    },
                    "max_keywords": {
                        "type": "integer",
                        "description": "Max number of keywords (default 10)"
                    }
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "doc_store",
            "description": "Save a document (title + content) to the local document store.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Document title"
                    },
                    "content": {
                        "type": "string",
                        "description": "Document content"
                    }
                },
                "required": ["title", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "doc_search",
            "description": "Search the local document store for documents matching a query.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mark_task_done",
            "description": "Mark a task as completed with a summary.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task": {
                        "type": "string",
                        "description": "Task description"
                    },
                    "summary": {
                        "type": "string",
                        "description": "Task summary"
                    }
                },
                "required": ["task", "summary"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "summarize_document",
            "description": "Summarize a PDF or TXT document using Groq AI.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_content": {
                        "type": "string",
                        "description": "The content of the file (extracted text from PDF or TXT)"
                    },
                    "file_type": {
                        "type": "string",
                        "description": "File type: 'pdf' or 'txt'"
                    },
                    "document_title": {
                        "type": "string",
                        "description": "Title of the document"
                    }
                },
                "required": ["file_content", "file_type", "document_title"]
            }
        }
    }
]
