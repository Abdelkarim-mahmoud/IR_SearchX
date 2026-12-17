"""Document Search & All Results view matching the reference results screenshot."""

import streamlit as st

from icons import source_badge_icon_svg
from service import (
    METHOD_LABELS,
    clean_text,
    compact_html,
    format_breadcrumb,
    highlighted_snippet,
    resolve_doc_meta,
)


def render_results_view(
    results: list[dict],
    query: str,
    doc_lookup: dict,
    method: str,
    elapsed: float | None = None,
) -> None:
    """Render search metadata and document result cards."""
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

    if not results:
        st.info(
            "No matching documents found. Try adjusting your query or changing the search method in Settings (⚙)."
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
    st.markdown("".join(cards_html), unsafe_allow_html=True)
