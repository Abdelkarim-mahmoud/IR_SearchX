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
    """Collapse newlines and indentation into single spaces without merging inline tags."""
    return " ".join(line.strip() for line in raw.splitlines() if line.strip()).strip()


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


_MIN_QUERY_MAX_RERANK_SCORE = 0.0
_MIN_ITEM_RERANK_SCORE = -1.0
_MIN_CHUNK_RERANK_SCORE = -0.5

_NO_ANSWER_PHRASES = (
    "does not contain enough information",
    "does not contain information",
    "information is insufficient",
    "insufficient information",
    "could not find relevant information",
    "no relevant information",
    "not mentioned in the provided context",
    "not provided in the context",
    "لا يحتوي السياق",
    "المعلومات غير كافية",
    "لا توجد معلومات كافية",
)


def _rerank_scores(service, query: str, texts: list[str]) -> list[float]:
    if not texts:
        return []
    pairs = [(query, text) for text in texts]
    raw_scores = service.reranker.model.predict(pairs)
    return [float(score) for score in raw_scores]


def filter_relevant_documents(service, query: str, results: list[dict], method: str) -> list[dict]:
    """Drop all results when the query is absent/unrelated to the corpus."""
    if not results:
        return []
    if method in ("boolean", "phrase", "wildcard"):
        return results

    texts = [
        f"{item.get('title') or ''}. {(item.get('content') or '')[:600]}"
        for item in results
    ]
    scores = _rerank_scores(service, query.strip(), texts)
    if not scores or max(scores) < _MIN_QUERY_MAX_RERANK_SCORE:
        return []

    return [
        item
        for item, score in zip(results, scores)
        if score >= _MIN_ITEM_RERANK_SCORE
    ]


def retrieve_related_chunks(service, query: str, top_k: int = 5) -> list[dict]:
    """Retrieve semantic RAG chunks and return [] if none are genuinely relevant."""
    cleaned = query.strip()
    if not cleaned:
        return []
    try:
        candidates = service.rag.retrieve(cleaned, top_k=max(int(top_k), 8))
    except Exception:
        return []

    if not candidates:
        return []

    texts = [f"{c.get('title') or ''}. {c.get('text') or ''}" for c in candidates]
    scores = _rerank_scores(service, cleaned, texts)
    if not scores or max(scores) < _MIN_QUERY_MAX_RERANK_SCORE:
        return []

    relevant = [
        chunk
        for chunk, score in sorted(
            zip(candidates, scores), key=lambda pair: pair[1], reverse=True
        )
        if score >= _MIN_CHUNK_RERANK_SCORE
    ]
    return relevant[: int(top_k)]


def run_document_search(service, query: str, method: str, top_k: int, operator: str):
    """Execute document search, enforce relevance gating, and measure time."""
    started = time.perf_counter()
    raw_results = service.search(
        query.strip(),
        method=method,
        top_k=int(top_k),
        operator=operator,
    )
    results = filter_relevant_documents(service, query, raw_results, method)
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


def _answer_reports_missing_info(answer: str) -> bool:
    lowered = (answer or "").lower()
    return any(phrase in lowered for phrase in _NO_ANSWER_PHRASES)


def run_rag_query(service, question: str, top_k: int):
    """Execute relevance-gated RAG retrieval + Groq generation."""
    started = time.perf_counter()
    relevant_chunks = retrieve_related_chunks(service, question, top_k=int(top_k))
    if not relevant_chunks:
        elapsed = time.perf_counter() - started
        return {
            "answer": "No relevant information was found for your question in the available sources.",
            "sources": [],
        }, elapsed

    api_key = resolve_groq_api_key()
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Configure it in Streamlit Secrets or as an environment variable."
        )
    from groq import Groq

    client = Groq(api_key=api_key)
    answer = service.rag.generate_answer(question.strip(), relevant_chunks, client)
    elapsed = time.perf_counter() - started

    if _answer_reports_missing_info(answer):
        return {"answer": answer, "sources": []}, elapsed

    return {"answer": answer, "sources": relevant_chunks}, elapsed
