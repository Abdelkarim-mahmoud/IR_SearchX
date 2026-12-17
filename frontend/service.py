"""Backend service wiring, query execution, and formatting helpers."""

import html
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.hybrid_search import HybridSearchEngine
from backend.loader import load_resources
from backend.rag_engine import RAGEngine
from backend.reranker import SearchReranker
from backend.search_engine import ClassicalSearchEngine
from backend.search_service import SearchService
from backend.semantic_search import SemanticSearchEngine

SEARCH_METHODS = [
    "hybrid",
    "boolean",
    "phrase",
    "wildcard",
    "tfidf",
    "bm25",
    "semantic",
    "rerank",
]

METHOD_LABELS = {
    "hybrid": "Hybrid Search",
    "boolean": "Boolean Search",
    "phrase": "Phrase Search",
    "wildcard": "Wildcard Search",
    "tfidf": "TF-IDF",
    "bm25": "BM25",
    "semantic": "Semantic Search",
    "rerank": "Reranking",
}

BADGE_BY_SOURCE_TYPE = {
    "official_documentation": "Docs",
    "community_qa": "Q&A",
    "research_repository": "Research",
}


@st.cache_resource
def initialize_system():
    """Load indexes and build SearchService once per Streamlit server process."""
    resources = load_resources()
    classical = ClassicalSearchEngine(resources)
    semantic = SemanticSearchEngine(resources)
    hybrid = HybridSearchEngine(classical, semantic)
    reranker = SearchReranker()
    rag = RAGEngine(resources)
    service = SearchService(classical, semantic, hybrid, reranker, rag)
    doc_lookup = {doc["doc_id"]: doc for doc in resources.get("corpus", [])}
    return service, resources, doc_lookup


def clean_text(value) -> str:
    return html.escape(str(value or ""))


def compact_html(raw: str) -> str:
    """Collapse newlines and indentation so CommonMark never splits HTML blocks into code/text."""
    collapsed = " ".join(line.strip() for line in raw.splitlines() if line.strip())
    return re.sub(r">\s+<", "><", collapsed).strip()


@st.cache_data(show_spinner=False)
def get_suggest_vocab(_resources: dict, max_words: int = 25000) -> list[str]:
    """Build a frequency-sorted list of clean word tokens from the inverted index."""
    inverted = _resources.get("inverted_index", {})
    clean = [
        (word, len(postings))
        for word, postings in inverted.items()
        if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{1,28}", word)
    ]
    clean.sort(key=lambda item: (-item[1], len(item[0]), item[0]))
    return [word for word, _ in clean[:max_words]]


def get_suggestions(query: str, resources: dict, limit: int = 6) -> list[str]:
    """Return word-based auto-suggestions from the inverted index sorted by document frequency."""
    raw = query or ""
    if not raw.strip():
        return []

    parts = raw.strip().lower().split()
    prefix_words = " ".join(parts[:-1])
    last_word = parts[-1]
    inverted = resources.get("inverted_index", {})

    matches = [
        (word, len(postings))
        for word, postings in inverted.items()
        if word.startswith(last_word) and re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{1,28}", word)
    ]
    matches.sort(key=lambda item: (-item[1], len(item[0]), item[0]))

    suggestions = []
    for word, _ in matches[:limit]:
        suggestions.append(f"{prefix_words} {word}".strip() if prefix_words else word)
    return suggestions


def highlighted_snippet(content: str, query: str, limit: int = 280) -> str:
    """Create a clean snippet with matched query terms bolded like Google results."""
    raw = re.sub(r"\s+", " ", str(content or "")).strip()
    if not raw:
        return ""
    snippet = raw[:limit]
    ellipsis = "..." if len(raw) > limit else ""
    terms = [term for term in re.findall(r"\w+", query or "") if len(term) > 1]
    if not terms:
        return clean_text(snippet) + ellipsis

    pattern = re.compile(
        "(" + "|".join(re.escape(t) for t in sorted(set(terms), key=len, reverse=True)) + ")",
        re.IGNORECASE,
    )
    parts = []
    cursor = 0
    for match in pattern.finditer(snippet):
        parts.append(clean_text(snippet[cursor:match.start()]))
        parts.append(f"<strong>{clean_text(match.group(0))}</strong>")
        cursor = match.end()
    parts.append(clean_text(snippet[cursor:]))
    return "".join(parts) + ellipsis


def format_breadcrumb(source: str, url: str) -> str:
    """Build a crisp breadcrumb like 'Python Documentation > tutorial > machine-learning'."""
    label = (source or "Document Collection").replace(" Official ", " ")
    if not url:
        return label
    parsed = urlparse(url)
    segments = [seg for seg in parsed.path.split("/") if seg]
    clean_segments = []
    for seg in segments[:3]:
        seg = seg.replace(".html", "").replace(".htm", "")
        if seg:
            clean_segments.append(seg)
    if clean_segments:
        return f"{label} › " + " › ".join(clean_segments)
    if parsed.netloc:
        return f"{label} › {parsed.netloc}"
    return label


def resolve_doc_meta(item: dict, doc_lookup: dict) -> tuple[str, str]:
    """Return (source_type, badge_label) for a search result or RAG source."""
    doc_id = item.get("doc_id")
    meta = doc_lookup.get(doc_id, {}) if doc_lookup else {}
    source_type = item.get("source_type") or meta.get("source_type", "")
    source = (item.get("source") or meta.get("source") or "").lower()
    url = (item.get("url") or "").lower()

    if not source_type:
        if "stack overflow" in source or "stackoverflow" in url:
            source_type = "community_qa"
        elif "arxiv" in source or "arxiv" in url:
            source_type = "research_repository"
        elif "python" in source or "docs.python" in url:
            source_type = "official_documentation"

    if url.endswith(".pdf"):
        badge = "PDF"
    else:
        badge = BADGE_BY_SOURCE_TYPE.get(source_type, "Article")
    return source_type, badge


def format_rag_answer_html(answer: str) -> str:
    """Escape answer text, preserve line breaks as <br>, and style [Source N] citations."""
    escaped = clean_text(answer or "").replace("\r\n", "\n").replace("\n", "<br>")
    return re.sub(
        r"\[Source\s+(\d+)\]",
        r'<span class="qx-citation-pill">Source \1</span>',
        escaped,
    )


def retrieve_related_chunks(service, query: str, top_k: int = 5) -> list[dict]:
    """Retrieve semantic RAG chunks related to the searched query without calling an LLM."""
    cleaned = query.strip()
    if not cleaned:
        return []
    try:
        return service.rag.retrieve(cleaned, top_k=int(top_k))
    except Exception:
        return []


def run_document_search(service, query: str, method: str, top_k: int, operator: str):
    """Execute document search and measure wall-clock execution time."""
    started = time.perf_counter()
    results = service.search(
        query.strip(),
        method=method,
        top_k=int(top_k),
        operator=operator,
    )
    elapsed = time.perf_counter() - started
    return results, elapsed


def resolve_groq_api_key() -> str | None:
    """Look up GROQ_API_KEY in Streamlit secrets or environment variables."""
    try:
        secret_val = st.secrets["GROQ_API_KEY"]
        if secret_val:
            return secret_val
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY")


def run_rag_query(service, question: str, top_k: int):
    """Execute RAG retrieval + Groq generation and return (output_dict, elapsed_seconds)."""
    api_key = resolve_groq_api_key()
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Configure it in Streamlit Secrets or as an environment variable."
        )
    from groq import Groq

    client = Groq(api_key=api_key)
    started = time.perf_counter()
    output = service.ask(question.strip(), client, top_k=int(top_k))
    elapsed = time.perf_counter() - started
    return output, elapsed
