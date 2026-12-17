"""Footer component matching the QueryX blue-and-white visual design."""

import streamlit as st

from icons import logo_svg, search_icon_svg, sparkle_icon_svg
from service import compact_html


def render_footer(resources: dict | None = None) -> None:
    """Render a clean footer matching QueryX branding, colors, and card styling."""
    doc_count = len((resources or {}).get("corpus", []))
    doc_label = f"{doc_count:,} Documents" if doc_count else "Indexed Corpus"

    st.markdown(
        compact_html(
            f"""
            <footer class="qx-footer" role="contentinfo">
              <div class="qx-footer-left">
                <span class="qx-footer-brand">
                  {logo_svg(20)}
                  <span>Query<span class="qx-brand-accent">X</span></span>
                </span>
                <span class="qx-footer-sep">•</span>
                <span class="qx-footer-tagline">Information Retrieval &amp; Question Answering Search Engine</span>
              </div>
              <div class="qx-footer-right">
                <span class="qx-footer-pill">{search_icon_svg("#0B63F6", 13)} {doc_label}</span>
                <span class="qx-footer-pill">{sparkle_icon_svg("#0B63F6", 13)} Hybrid IR &amp; RAG</span>
                <span class="qx-footer-copy">© 2026 QueryX</span>
              </div>
            </footer>
            """
        ),
        unsafe_allow_html=True,
    )
