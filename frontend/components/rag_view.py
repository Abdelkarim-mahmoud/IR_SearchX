"""RAG Question Answering view matching the reference RAG screenshot."""

import streamlit as st

from icons import source_badge_icon_svg, sparkle_icon_svg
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
        st.session_state.rag_elapsed = elapsed
        st.session_state.rag_error = None
    except Exception as exc:
        st.session_state.rag_output = None
        st.session_state.rag_query = question
        st.session_state.rag_error = str(exc)


def render_rag_view(service, doc_lookup: dict) -> None:
    """Render the Answer (RAG) card and cited Sources section."""
    current_query = st.session_state.get("search_query", "").strip()
    rag_query = st.session_state.get("rag_query", "").strip()
    rag_output = st.session_state.get("rag_output")
    rag_error = st.session_state.get("rag_error")

    if current_query and current_query != rag_query and not rag_error:
        st.info(f'Ready to answer: **"{current_query}"** using Retrieval-Augmented Generation.')
        if st.button("Generate Answer (RAG)", icon=":material/auto_awesome:", key="trigger_rag_for_current", type="primary"):
            _execute_and_store_rag(service, current_query)
            st.rerun()
        if not rag_output:
            return

    if rag_error:
        st.error(rag_error)
        if current_query and st.button("Retry RAG Answer", key="retry_rag_btn"):
            _execute_and_store_rag(service, current_query)
            st.rerun()
        return

    if not rag_output:
        st.info("Type a question in the search bar above and press Enter (or click search) to get an Answer (RAG).")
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
              <div class="qx-rag-sources-header">
                <span>Sources ({len(sources)}) {chevron}</span>
              </div>
              {"".join(source_rows_html)}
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
