
import os
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.loader import load_resources
from backend.search_engine import ClassicalSearchEngine
from backend.semantic_search import SemanticSearchEngine
from backend.hybrid_search import HybridSearchEngine
from backend.reranker import SearchReranker
from backend.rag_engine import RAGEngine
from backend.search_service import SearchService


st.set_page_config(
    page_title="IR SearchX",
    page_icon="🔎",
    layout="wide"
)


@st.cache_resource
def initialize_system():
    resources = load_resources()

    classical = ClassicalSearchEngine(resources)
    semantic = SemanticSearchEngine(resources)
    hybrid = HybridSearchEngine(classical, semantic)
    reranker = SearchReranker()
    rag = RAGEngine(resources)

    service = SearchService(
        classical,
        semantic,
        hybrid,
        reranker,
        rag
    )

    return service, resources


def get_suggestions(query, resources, limit=6):
    query = query.strip().lower()

    if not query:
        return []

    words = set(resources["inverted_index"].keys())
    suggestions = set()

    for word in words:
        if word.startswith(query):
            suggestions.add(word)

    for doc in resources["corpus"]:
        title = doc.get("title", "").strip()
        if title and title.lower().startswith(query):
            suggestions.add(title)

    return sorted(suggestions, key=lambda item: (len(item), item))[:limit]


def apply_suggestion(value):
    st.session_state["search_query"] = value


st.title("🔎 IR SearchX")
st.caption("Intelligent Information Retrieval and Question Answering")

try:
    with st.spinner("Loading search engines and indexes..."):
        service, resources = initialize_system()

    st.success(
        f"System ready | {len(resources['corpus']):,} documents loaded"
    )

except Exception as error:
    st.error(f"System initialization failed: {error}")
    st.stop()


tab_search, tab_qa, tab_about = st.tabs(
    ["Document Search", "RAG Question Answering", "About"]
)


with tab_search:
    st.subheader("Search the Document Collection")

    query = st.text_input(
        "Enter your search query",
        key="search_query",
        placeholder="Example: machine learning"
    )

    if query.strip():
        suggestions = get_suggestions(query, resources)

        if suggestions:
            st.caption("Suggestions")
            columns = st.columns(3)

            for index, suggestion in enumerate(suggestions):
                with columns[index % 3]:
                    st.button(
                        suggestion,
                        key=f"suggestion_{index}_{suggestion}",
                        on_click=apply_suggestion,
                        args=(suggestion,)
                    )

    col1, col2 = st.columns([2, 1])

    with col1:
        method = st.selectbox(
            "Search Method",
            [
                "hybrid",
                "boolean",
                "phrase",
                "wildcard",
                "tfidf",
                "bm25",
                "semantic",
                "rerank"
            ],
            format_func=lambda value: {
                "hybrid": "Hybrid Search",
                "boolean": "Boolean Search",
                "phrase": "Phrase Search",
                "wildcard": "Wildcard Search",
                "tfidf": "TF-IDF",
                "bm25": "BM25",
                "semantic": "Semantic Search",
                "rerank": "Reranking"
            }[value]
        )

    with col2:
        top_k = st.number_input(
            "Number of Results",
            min_value=1,
            max_value=50,
            value=10
        )

    operator = "AND"

    if method == "boolean":
        operator = st.selectbox(
            "Boolean Operator",
            ["AND", "OR", "NOT"],
            format_func=lambda value: {
                "AND": "AND (All terms)",
                "OR": "OR (Any term)",
                "NOT": "NOT (Exclude later terms)"
            }[value]
        )

    if st.button("Search", type="primary"):
        if not query.strip():
            st.warning("Please enter a search query.")
        else:
            try:
                with st.spinner("Searching documents..."):
                    results = service.search(
                        query,
                        method=method,
                        top_k=int(top_k),
                        operator=operator
                    )

                st.subheader(f"Found {len(results)} results")

                if not results:
                    st.info("No matching documents found.")

                for index, result in enumerate(results, start=1):
                    title = result.get("title") or "Untitled"
                    score = result.get("score")

                    with st.expander(f"{index}. {title}", expanded=(index == 1)):
                        if score is not None:
                            st.write(f"**Score:** {score:.4f}")

                        st.write(
                            f"**Source:** {result.get('source', 'Unknown')}"
                        )

                        url = result.get("url")
                        if url:
                            st.markdown(f"[Open original document]({url})")

                        content = result.get("content", "")
                        if content:
                            st.write(content)

            except Exception as error:
                st.error(f"Search failed: {error}")


with tab_qa:
    st.subheader("Ask Questions About the Documents")

    question = st.text_input(
        "Ask a question",
        placeholder="Example: What is machine learning?",
        key="rag_question"
    )

    rag_top_k = st.number_input(
        "Number of retrieved chunks",
        min_value=1,
        max_value=20,
        value=5,
        key="rag_top_k"
    )

    if st.button("Generate Answer", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            api_key = None

            try:
                api_key = st.secrets["GROQ_API_KEY"]
            except Exception:
                api_key = os.getenv("GROQ_API_KEY")

            if not api_key:
                st.error(
                    "GROQ_API_KEY is missing. Configure it in "
                    "Streamlit Secrets or as an environment variable."
                )
            else:
                try:
                    from groq import Groq

                    client = Groq(api_key=api_key)

                    with st.spinner("Retrieving information and generating answer..."):
                        output = service.ask(
                            question,
                            client,
                            top_k=int(rag_top_k)
                        )

                    st.markdown("### Answer")
                    st.write(output["answer"])

                    st.markdown("### Sources")

                    for index, source in enumerate(output["sources"], start=1):
                        with st.expander(
                            f"Source {index}: {source.get('title', 'Untitled')}"
                        ):
                            st.write(source.get("text", ""))

                            url = source.get("url")
                            if url:
                                st.markdown(f"[Open source]({url})")

                except Exception as error:
                    st.error(f"Question answering failed: {error}")


with tab_about:
    st.subheader("About IR SearchX")

    st.write(
        "IR SearchX is an Information Retrieval system that combines "
        "classical search, semantic search, hybrid ranking, reranking, "
        "and Retrieval-Augmented Generation (RAG)."
    )

    st.markdown("""
    **Search capabilities**
    - Boolean Search
    - Phrase Search
    - Wildcard Search
    - TF-IDF
    - BM25
    - Semantic Search
    - Hybrid Search
    - Reranking

    **Question Answering**
    - Retrieves relevant document chunks.
    - Generates answers using the retrieved context.
    - Displays supporting sources.
    """)
