"""RAG Question Answering view with dedicated question search box and cited sources."""

import streamlit as st

from icons import search_icon_svg, source_badge_icon_svg, sparkle_icon_svg
from service import (
    clean_text,
    compact_html,
    format_rag_answer_html,
    resolve_doc_meta,
    run_rag_query,
)


def _execute_and_store_rag(service, question: str) -> None:
    try:
        with st.spinner("Retrieving sources and generating an answer..."):
            output, elapsed = run_rag_query(
                service,
                question,
                top_k=st.session_state.get("rag_top_k", 5),
            )
        st.session_state.rag_output = output
        st.session_state.rag_query = question
        st.session_state.search_query = question
        st.session_state._rag_synced_query = question
        st.session_state.rag_elapsed = elapsed
        st.session_state.rag_error = None
    except Exception as exc:
        st.session_state.rag_output = None
        st.session_state.rag_query = question
        st.session_state.rag_error = str(exc)


def _render_rag_search_box(service) -> None:
    """Render a dedicated question input box right inside the RAG tab."""
    current_query = st.session_state.get("search_query", "").strip()
    if current_query and st.session_state.get("_rag_synced_query") != current_query:
        st.session_state.rag_question_input = current_query
        st.session_state._rag_synced_query = current_query
    elif "rag_question_input" not in st.session_state:
        st.session_state.rag_question_input = ""

    with st.form("rag_question_form", clear_on_submit=False):
        st.markdown(
            compact_html(
                f"""
                <span class="qx-rag-search-marker"></span>
                <div class="qx-rag-box-heading">
                  {sparkle_icon_svg("#0B63F6", 16)}
                  <span>Ask a question across the document collection</span>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
        with st.container(horizontal=True, vertical_alignment="center", wrap=False, gap="small"):
            st.markdown(
                f'<span class="qx-rag-pill-marker"></span>'
                f'<div class="qx-pill-icon">{search_icon_svg("#0B63F6", 18)}</div>',
                unsafe_allow_html=True,
                width="content",
            )
            question_val = st.text_input(
                "Ask a question",
                key="rag_question_input",
                placeholder="e.g., Explain what is dropout in deep learning?",
                label_visibility="collapsed",
            )
            submitted = st.form_submit_button(
                "Ask with RAG",
                icon=":material/auto_awesome:",
                type="primary",
            )

    if submitted:
        cleaned = (question_val or "").strip()
        if not cleaned:
            st.warning("Enter a question first to generate an answer.")
        else:
            _execute_and_store_rag(service, cleaned)
            st.rerun()


def render_rag_view(service, doc_lookup: dict) -> None:
    """Render the dedicated RAG search box, Answer (RAG) card, and cited Sources."""
    _render_rag_search_box(service)

    rag_output = st.session_state.get("rag_output")
    rag_error = st.session_state.get("rag_error")
    rag_query = st.session_state.get("rag_query", "").strip()

    if rag_error:
        st.error(rag_error)
        if rag_query and st.button("Retry RAG Answer", key="retry_rag_btn"):
            _execute_and_store_rag(service, rag_query)
            st.rerun()
        return

    if not rag_output:
        st.info("Type your question above and click Ask with RAG (or press Enter) to get a cited answer.")
        return

    answer_html = format_rag_answer_html(rag_output.get("answer", ""))
    sources = rag_output.get("sources", []) or []
    sources_open = st.session_state.get("rag_sources_expanded", True)
    chevron = "⌄" if sources_open else "›"

    source_rows_html = []
    if sources_open:
        for src in sources:
            title = clean_text(src.get("title") or "Untitled Source")
            source_name = clean_text(src.get("source") or "Document Collection")
            url = src.get("url") or ""
            safe_url = clean_text(url)
            source_type, _ = resolve_doc_meta(src, doc_lookup)
            icon_svg = source_badge_icon_svg(source_type)

            if url:
                title_block = (
                    f'<a class="qx-rag-source-title" href="{safe_url}" '
                    f'target="_blank" rel="noopener noreferrer">{title}</a>'
                )
            else:
                title_block = f'<div class="qx-rag-source-title">{title}</div>'

            score = src.get("score")
            meta_line = source_name
            if isinstance(score, (int, float)):
                meta_line += f" · Relevance {score:.3f}"

            source_rows_html.append(
                compact_html(
                    f"""
                    <div class="qx-rag-source-row">
                      <span class="qx-rag-source-icon">{icon_svg}</span>
                      <div>
                        {title_block}
                        <div class="qx-rag-source-meta">{meta_line}</div>
                      </div>
                    </div>
                    """
                )
            )

    sources_section_html = ""
    if sources:
        sources_section_html = (
            f'<div class="qx-rag-sources-header"><span>Sources ({len(sources)}) {chevron}</span></div>'
            + "".join(source_rows_html)
        )

    st.markdown(
        compact_html(
            f"""
            <div class="qx-rag-card">
              <div class="qx-rag-body">
                <div class="qx-rag-title-row">
                  {sparkle_icon_svg("#0B63F6", 19)}
                  <span class="qx-rag-title">Answer (RAG)</span>
                </div>
                <div class="qx-rag-answer">{answer_html}</div>
              </div>
              {sources_section_html}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    if sources:
        with st.expander("Inspect retrieved source excerpts", expanded=False):
            for idx, src in enumerate(sources, start=1):
                title = src.get("title") or "Untitled Source"
                st.markdown(f"**[Source {idx}] {title}**")
                st.write(src.get("text", ""))
                if src.get("url"):
                    st.markdown(f"[Open source]({src['url']})")
                if idx < len(sources):
                    st.divider()
