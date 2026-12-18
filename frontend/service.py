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


_ARABIC_CHAR_RE = re.compile(r"[\u0600-\u06FF]")
_ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670]")

_ARABIC_CORPUS_TOPICS: list[tuple[str, str]] = [
    ("التعلم الآلي", "machine"),
    ("التعلم العميق", "deep"),
    ("الشبكات العصبية", "neural"),
    ("التعلم المعزز", "reinforcement"),
    ("معالجة اللغات الطبيعية", "nlp"),
    ("استرجاع المعلومات", "retrieval"),
    ("تحليل المشاعر", "sentiment"),
    ("التصنيف", "classification"),
    ("التعلم الخاضع للإشراف", "supervised"),
    ("التعلم غير الخاضع للإشراف", "unsupervised"),
    ("الشبكات العصبية الالتفافية", "cnn"),
    ("تضمين الكلمات", "embeddings"),
]


def _normalize_arabic(text: str) -> str:
    cleaned = _ARABIC_DIACRITICS_RE.sub("", text or "")
    return (
        cleaned.replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ى", "ي")
        .replace("ة", "ه")
        .strip()
    )


@st.cache_resource(show_spinner=False)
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
def get_suggest_vocab(_resources: dict, max_words: int = 8000) -> list[str]:
    """Build a frequency-sorted vocabulary of English & Arabic terms extracted from the data."""
    inverted = _resources.get("inverted_index", {})

    index_terms: list[tuple[str, int]] = []
    for word, postings in inverted.items():
        if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]{1,28}", word):
            index_terms.append((word, len(postings)))
        elif re.fullmatch(r"[\u0600-\u06FF]{2,28}", word):
            index_terms.append((word, len(postings)))

    seen_words = {w for w, _ in index_terms}
    arabic_freq: dict[str, int] = {}
    for doc in _resources.get("corpus", []):
        text = f"{doc.get('title', '')} {doc.get('content', '')[:1200]}"
        if _ARABIC_CHAR_RE.search(text):
            for tok in re.findall(r"[\u0600-\u06FF]{2,28}", text):
                if tok not in seen_words:
                    arabic_freq[tok] = arabic_freq.get(tok, 0) + 1
    for tok, count in arabic_freq.items():
        index_terms.append((tok, count))

    for ar_phrase, corpus_key in _ARABIC_CORPUS_TOPICS:
        if corpus_key in inverted and ar_phrase not in seen_words:
            index_terms.append((ar_phrase, len(inverted[corpus_key])))
            seen_words.add(ar_phrase)

    index_terms.sort(key=lambda item: (-item[1], len(item[0]), item[0]))
    return [word for word, _ in index_terms[:max_words]]


def _arabic_matches_prefix(candidate: str, query_norm: str) -> bool:
    cand_norm = _normalize_arabic(candidate)
    if cand_norm.startswith(query_norm):
        return True
    stripped_cand = cand_norm[2:] if cand_norm.startswith("ال") else cand_norm
    stripped_query = query_norm[2:] if query_norm.startswith("ال") else query_norm
    if stripped_query and stripped_cand.startswith(stripped_query):
        return True
    return any(part.startswith(query_norm) for part in cand_norm.split())


def get_suggestions(query: str, resources: dict, limit: int = 6) -> list[str]:
    """Return bilingual (Arabic & English) word/topic auto-suggestions from the data."""
    raw = query or ""
    if not raw.strip():
        return []

    vocab = get_suggest_vocab(resources)

    if _ARABIC_CHAR_RE.search(raw):
        query_norm = _normalize_arabic(raw)
        matches = [
            term
            for term in vocab
            if _ARABIC_CHAR_RE.search(term) and _arabic_matches_prefix(term, query_norm)
        ]
        return matches[:limit]

    parts = raw.strip().lower().split()
    prefix_words = " ".join(parts[:-1])
    last_word = parts[-1]

    matches = [
        word
        for word in vocab
        if not _ARABIC_CHAR_RE.search(word) and word.startswith(last_word)
    ]

    suggestions = []
    for word in matches[:limit]:
        suggestions.append(f"{prefix_words} {word}".strip() if prefix_words else word)
    return suggestions



def get_spelling_suggestion(query: str, resources: dict) -> str | None:
    """Return an optional corrected query using the existing K-gram and inverted indexes."""
    import re
    from backend.spelling_correction import final_spelling_correction

    if not query or not query.strip():
        return None

    kgram_index = resources.get("kgram_index", {})
    inverted_index = resources.get("inverted_index", {})

    if not kgram_index or not inverted_index or "*" in query:
        return None

    # Derive term frequency from the existing inverted index.
    term_frequency = {}
    for term, postings in inverted_index.items():
        if isinstance(postings, dict):
            term_frequency[term] = sum(
                len(pos) if isinstance(pos, (list, tuple, set)) else 1
                for pos in postings.values()
            )
        else:
            term_frequency[term] = 1

    corrected_query = query

    for match in re.finditer(r"[A-Za-z][A-Za-z0-9_-]*", query):
        word = match.group(0)
        normalized = word.lower()

        if len(normalized) < 3 or normalized in inverted_index:
            continue

        suggestions = final_spelling_correction(
            normalized,
            kgram_index,
            term_frequency,
            max_distance=2,
            top_n=1,
        )

        if suggestions:
            candidate = suggestions[0]["word"]
            corrected_query = (
                corrected_query[:match.start()]
                + candidate
                + corrected_query[match.end():]
            )

    return corrected_query if corrected_query.lower() != query.lower() else None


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


def filter_relevant_documents(
    service,
    query: str,
    results: list[dict],
    method: str,
    top_k: int = 10,
) -> list[dict]:
    """Filter out unrelated results while honoring the requested Number of Results (top_k)."""
    if not results:
        return []
    target_k = max(1, int(top_k))
    if method in ("boolean", "phrase", "wildcard"):
        return results[:target_k]

    texts = [
        f"{item.get('title') or ''}. {(item.get('content') or '')[:600]}"
        for item in results
    ]
    scores = _rerank_scores(service, query.strip(), texts)
    if not scores:
        return []

    # Keep retrieved candidates and use the Cross-Encoder only for ranking.
    ranked = sorted(
        zip(results, scores),
        key=lambda pair: pair[1],
        reverse=True,
    )
    return [item for item, _ in ranked[:target_k]]


def retrieve_related_chunks(
    service,
    query: str,
    top_k: int | None = None,
    result_count: int | None = None,
) -> list[dict]:
    """
    Retrieve semantic chunks related to the query.
    Returns a variable number of genuinely relevant chunks (not fixed to 5), or [] if unrelated.
    """
    cleaned = query.strip()
    if not cleaned:
        return []

    pool_k = 14 if top_k is None else max(int(top_k), 12)
    try:
        candidates = service.rag.retrieve(cleaned, top_k=pool_k)
    except Exception:
        return []

    if not candidates:
        return []

    texts = [f"{c.get('title') or ''}. {c.get('text') or ''}" for c in candidates]
    scores = _rerank_scores(service, cleaned, texts)
    if not scores or max(scores) < _MIN_QUERY_MAX_RERANK_SCORE:
        return []

    sorted_pairs = sorted(zip(candidates, scores), key=lambda pair: pair[1], reverse=True)
    # Prefer high-confidence chunks (>= 0.0); fall back to >= -0.5 if fewer than 2 strong hits
    strong = [chunk for chunk, score in sorted_pairs if score >= 0.0]
    relevant = strong if len(strong) >= 2 else [
        chunk for chunk, score in sorted_pairs if score >= _MIN_CHUNK_RERANK_SCORE
    ]

    if top_k is not None:
        return relevant[: int(top_k)]

    # Dynamic cap proportional to the number of returned search results (varies naturally)
    if result_count is not None:
        cap = max(2, min(int(result_count), 10))
        return relevant[:cap]
    return relevant[:10]


@st.cache_data(show_spinner=False, max_entries=64)
def _cached_search_bundle(
    _service,
    cleaned_query: str,
    method: str,
    target_k: int,
    operator: str,
) -> tuple[list[dict], list[dict]]:
    """Run search + chunk retrieval with a single batched CrossEncoder pass and cache results."""
    fetch_k = target_k if method in ("boolean", "phrase", "wildcard") else min(max(target_k + 4, 12), 24)
    raw_results = _service.search(
        cleaned_query,
        method=method,
        top_k=fetch_k,
        operator=operator,
    )

    try:
        chunk_candidates = _service.rag.retrieve(cleaned_query, top_k=8)
    except Exception:
        chunk_candidates = []

    if method in ("boolean", "phrase", "wildcard"):
        docs = raw_results[:target_k]
        chunks = retrieve_related_chunks(_service, cleaned_query, result_count=len(docs))
        return docs, chunks

    doc_texts = [
        f"{item.get('title') or ''}. {(item.get('content') or '')[:240]}"
        for item in raw_results
    ]
    chunk_texts = [
        f"{c.get('title') or ''}. {(c.get('text') or '')[:240]}"
        for c in chunk_candidates
    ]

    all_scores = _rerank_scores(_service, cleaned_query, doc_texts + chunk_texts)
    doc_scores = all_scores[: len(doc_texts)]
    chunk_scores = all_scores[len(doc_texts) :]

    if not doc_scores:
        docs = []
    else:
        # Keep retrieved candidates even when all Cross-Encoder scores are negative.
        # The Cross-Encoder ranks results; it does not decide whether candidates exist.
        ranked_docs = sorted(
            zip(raw_results, doc_scores),
            key=lambda pair: pair[1],
            reverse=True,
        )
        docs = [item for item, _ in ranked_docs[:target_k]]

    if not chunk_scores or max(chunk_scores) < _MIN_QUERY_MAX_RERANK_SCORE:
        chunks = []
    else:
        sorted_pairs = sorted(zip(chunk_candidates, chunk_scores), key=lambda pair: pair[1], reverse=True)
        strong = [c for c, s in sorted_pairs if s >= 0.0]
        relevant_chunks = strong if len(strong) >= 2 else [c for c, s in sorted_pairs if s >= _MIN_CHUNK_RERANK_SCORE]
        cap = max(2, min(len(docs), 10)) if docs else 4
        chunks = relevant_chunks[:cap]

    return docs, chunks


def execute_search_bundle(
    service,
    query: str,
    method: str,
    top_k: int,
    operator: str,
) -> tuple[list[dict], list[dict], float]:
    """Fast single-pass search + related chunks execution with wall-clock timing."""
    started = time.perf_counter()
    cleaned = query.strip()
    if not cleaned:
        return [], [], 0.0
    docs, chunks = _cached_search_bundle(service, cleaned, method, max(1, int(top_k)), operator)
    elapsed = time.perf_counter() - started
    return docs, chunks, elapsed


def run_document_search(service, query: str, method: str, top_k: int, operator: str):
    """Execute document search, over-fetch to preserve Number of Results after gating, and measure time."""
    docs, _, elapsed = execute_search_bundle(service, query, method, top_k, operator)
    return docs, elapsed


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
