"""About & Help informational views for QueryX."""

import streamlit as st

from icons import brand_html
from service import compact_html


def render_about_view(resources: dict) -> None:
    """Render the About QueryX tab/section."""
    corpus_count = len(resources.get("corpus", []))
    chunk_count = len(resources.get("rag_chunks", []))

    st.markdown(
        compact_html(
            f"""
            <div class="qx-info-card">
              <h3>About QueryX</h3>
              <p>
                <strong>QueryX</strong> is an Information Retrieval &amp; Retrieval-Augmented Generation (RAG)
                search engine built to query <strong>{corpus_count:,}</strong> indexed technical documents
                ({chunk_count:,} semantic RAG chunks) across Python Official Documentation, Stack Overflow Q&amp;A,
                and arXiv research papers.
              </p>
            </div>
            <div class="qx-info-card">
              <h3>Supported Retrieval Methods</h3>
              <ul>
                <li><strong>Hybrid Search:</strong> Combines lexical matching with dense vector similarity.</li>
                <li><strong>Classical Models:</strong> Boolean (AND / OR / NOT), Phrase, Wildcard (<code>*</code>), TF-IDF, and BM25.</li>
                <li><strong>Semantic &amp; Reranking:</strong> FAISS multilingual embeddings with cross-encoder reranking.</li>
                <li><strong>RAG Question Answering:</strong> Retrieves top relevant passages and synthesizes source-cited answers.</li>
              </ul>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_help_view() -> None:
    """Render a dedicated Help page accessible from the top navigation bar."""
    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        wrap=False,
    ):
        st.markdown(brand_html(large=False), unsafe_allow_html=True, width="content")
        if st.button("← Back to Search", key="help_back_btn", wrap=False):
            st.session_state.page_mode = "home"
            st.rerun()

    st.markdown("<div style='height: 14px'></div>", unsafe_allow_html=True)
    st.markdown(
        compact_html(
            """
            <div class="qx-info-card">
              <h3>How to Use QueryX</h3>
              <ul>
                <li><strong>Document Search:</strong> Enter keywords and click <em>Search</em> (or press Enter) to browse ranked documents across Python Docs, Stack Overflow, and arXiv.</li>
                <li><strong>Ask with RAG:</strong> Enter a natural-language question and click <em>Ask with RAG</em> to generate an answer grounded in retrieved sources with citations.</li>
                <li><strong>Search Settings (⚙):</strong> Click the gear icon in the top-right corner to switch between Hybrid, BM25, TF-IDF, Semantic, Reranking, Boolean, Phrase, or Wildcard search.</li>
                <li><strong>Wildcard &amp; Boolean Tips:</strong> Use <code>*</code> in Wildcard mode (e.g., <code>neural*</code>) or select <code>AND</code> / <code>OR</code> / <code>NOT</code> in Boolean mode.</li>
              </ul>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
