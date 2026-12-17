"""Document Search & All Results view with Related Chunks panel alongside results."""

import streamlit as st

from icons import source_badge_icon_svg, sparkle_icon_svg
from service import (
    METHOD_LABELS,
    clean_text,
    compact_html,
    format_breadcrumb,
    highlighted_snippet,
    resolve_doc_meta,
)


def _render_chunks_panel(chunks: list[dict], query: str, doc_lookup: dict) -> None:
    """Render semantic chunks related to the searched query alongside document results."""
    if not chunks:
        return

    chunk_cards = []
    for chunk in chunks:
        title = clean_text(chunk.get("title") or "Untitled Source")
        source = clean_text(chunk.get("source") or "Collection")
        url = chunk.get("url") or ""
        safe_url = clean_text(url)
        score = chunk.get("score")
        text_html = highlighted_snippet(chunk.get("text", ""), query, limit=240)
        source_type, _ = resolve_doc_meta(chunk, doc_lookup)
        icon_svg = source_badge_icon_svg(source_type)

        score_badge = (
            f'<span class="qx-chunk-score">{score:.3f}</span>'
            if isinstance(score, (int, float))
            else ""
        )
        title_block = (
            f'<a class="qx-chunk-doc-title" href="{safe_url}" target="_blank" rel="noopener noreferrer">{title}</a>'
            if url
            else f'<div class="qx-chunk-doc-title">{title}</div>'
        )

        chunk_cards.append(
            f'<div class="qx-chunk-card">'
            f'<div class="qx-chunk-meta"><span class="qx-chunk-source">{icon_svg} {source}</span>{score_badge}</div>'
            f'{title_block}'
            f'<div class="qx-chunk-text">{text_html}</div>'
            f'</div>'
        )

    st.markdown(
        compact_html(
            f"""
            <aside class="qx-chunks-panel" aria-label="Related Chunks">
              <div class="qx-chunks-heading">
                <span class="qx-chunks-title">{sparkle_icon_svg("#0B63F6", 17)} Related Chunks</span>
                <span class="qx-chunks-count">{len(chunks)}</span>
              </div>
              {"".join(chunk_cards)}
            </aside>
            """
        ),
        unsafe_allow_html=True,
    )


def render_results_view(
    results: list[dict],
    query: str,
    doc_lookup: dict,
    method: str,
    elapsed: float | None = None,
    chunks: list[dict] | None = None,
) -> None:
    """Render search metadata, document result cards, and related chunks alongside."""
    method_label = METHOD_LABELS.get(method, "Hybrid Search")
    time_str = f" ({elapsed:.2f} seconds)" if isinstance(elapsed, (int, float)) else ""

    st.markdown(
        compact_html(
            f"""
            <div class="qx-results-wrap">
              <div class="qx-results-meta">
                <span>About {len(results):,} results{clean_text(time_str)}</span>
                <span class="qx-method-chip">{clean_text(method_label)}</span>
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    if not query.strip():
        st.info("Enter a query in the search bar above to find matching documents.")
        return

    if not results and not chunks:
        st.info(
            "No matching documents found. Try adjusting your query or changing the search method."
        )
        return

    cards_html = ['<div class="qx-results-wrap">']
    for item in results:
        title = clean_text(item.get("title") or "Untitled Document")
        source = item.get("source") or "Document Collection"
        url = item.get("url") or ""
        safe_url = clean_text(url)
        content = item.get("content", "")
        score = item.get("score")

        source_type, badge = resolve_doc_meta(item, doc_lookup)
        crumb = clean_text(format_breadcrumb(source, url))
        snippet = highlighted_snippet(content, query)
        icon_svg = source_badge_icon_svg(source_type)

        if url:
            title_html = (
                f'<a class="qx-result-title" href="{safe_url}" '
                f'target="_blank" rel="noopener noreferrer">{title}</a>'
            )
        else:
            title_html = f'<div class="qx-result-title">{title}</div>'

        score_html = (
            f'<span class="qx-result-score">Score {score:.4f}</span>'
            if isinstance(score, (int, float))
            else ""
        )

        cards_html.append(
            compact_html(
                f"""
                <article class="qx-result-card">
                  <div class="qx-result-header">
                    <div class="qx-result-crumb-row">
                      <span class="qx-result-icon-box">{icon_svg}</span>
                      <span class="qx-result-crumb">{crumb}</span>
                    </div>
                    <span class="qx-result-badge">{clean_text(badge)}</span>
                  </div>
                  <div>{title_html}{score_html}</div>
                  <div class="qx-result-snippet">{snippet}</div>
                </article>
                """
            )
        )
    cards_html.append("</div>")

    if chunks:
        docs_col, chunks_col = st.columns([1.65, 1.0], gap="large", vertical_alignment="top")
        with docs_col:
            if results:
                st.markdown("".join(cards_html), unsafe_allow_html=True)
            else:
                st.info("No exact document matches for this method, showing related semantic chunks.")
        with chunks_col:
            _render_chunks_panel(chunks, query, doc_lookup)
    else:
        st.markdown("".join(cards_html), unsafe_allow_html=True)
