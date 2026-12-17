"""Home / Landing view for QueryX matching the reference visual design."""

import streamlit as st

from components.navbar import render_home_navbar, render_search_controls
from icons import (
    brand_html,
    feature_bolt_svg,
    feature_doc_svg,
    feature_layers_svg,
    home_corner_waves_html,
    lens_icon_svg,
    mic_icon_svg,
    search_icon_svg,
)
from service import (
    compact_html,
    get_suggestions,
    run_document_search,
    run_rag_query,
)


def _apply_suggestion_callback(suggestion: str) -> None:
    st.session_state.search_query = suggestion
    st.session_state.home_query_input = suggestion


def _render_feature_highlights() -> None:
    st.markdown(
        compact_html(
            f"""
            <div class="qx-features-grid">
              <div class="qx-feature-item">
                <div class="qx-feature-icon">{feature_doc_svg()}</div>
                <div>
                  <div class="qx-feature-title">Document Search</div>
                  <div class="qx-feature-desc">Find relevant documents from the collection</div>
                </div>
              </div>
              <div class="qx-feature-item">
                <div class="qx-feature-icon">{feature_layers_svg()}</div>
                <div>
                  <div class="qx-feature-title">RAG Question Answering</div>
                  <div class="qx-feature-desc">Get precise answers with cited sources</div>
                </div>
              </div>
              <div class="qx-feature-item">
                <div class="qx-feature-icon">{feature_bolt_svg()}</div>
                <div>
                  <div class="qx-feature-title">Fast &amp; Accurate</div>
                  <div class="qx-feature-desc">Powered by IR and Retrieval-Augmented Generation</div>
                </div>
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_home_view(service, resources: dict) -> None:
    """Render the complete QueryX Home page."""
    st.markdown(home_corner_waves_html(), unsafe_allow_html=True)
    render_home_navbar()

    st.markdown(brand_html(large=True), unsafe_allow_html=True)
    st.markdown(
        '<div class="qx-home-subtitle">Information Retrieval &amp; Question Answering Search Engine</div>',
        unsafe_allow_html=True,
    )

    with st.form("home_search_form", clear_on_submit=False):
        st.markdown('<span class="qx-home-search-marker"></span>', unsafe_allow_html=True)
        with st.container(horizontal=True, vertical_alignment="center", wrap=False, gap="small"):
            st.markdown(
                f'<span class="qx-pill-marker"></span>'
                f'<div class="qx-pill-icon">{search_icon_svg("#0B63F6", 19)}</div>',
                unsafe_allow_html=True,
                width="content",
            )
            query = st.text_input(
                "Search",
                key="home_query_input",
                placeholder="Search for documents, topics, or ask a question...",
                label_visibility="collapsed",
            )
            st.markdown(
                f'<div class="qx-bar-icons">{mic_icon_svg(18)}{lens_icon_svg(18)}</div>',
                unsafe_allow_html=True,
                width="content",
            )

        with st.container(
            horizontal=True,
            horizontal_alignment="center",
            vertical_alignment="center",
            wrap=True,
            gap="medium",
        ):
            st.markdown('<span class="qx-cta-marker"></span>', unsafe_allow_html=True, width="content")
            search_clicked = st.form_submit_button(
                "Search",
                icon=":material/search:",
                type="primary",
            )
            rag_clicked = st.form_submit_button(
                "Ask with RAG",
                icon=":material/auto_awesome:",
                type="secondary",
            )

    render_search_controls(service=service, auto_refresh=False, centered=True)

    if query.strip():
        suggestions = get_suggestions(query, resources, limit=6)
        if suggestions:
            with st.container(
                horizontal=True,
                horizontal_alignment="center",
                vertical_alignment="center",
                wrap=True,
                gap="small",
            ):
                st.markdown('<span class="qx-suggestions-marker"></span>', unsafe_allow_html=True, width="content")
                for idx, suggestion in enumerate(suggestions):
                    st.button(
                        suggestion,
                        key=f"home_sugg_{idx}",
                        wrap=False,
                        on_click=_apply_suggestion_callback,
                        args=(suggestion,),
                    )

    if search_clicked:
        cleaned = query.strip()
        if not cleaned:
            st.warning("Enter a query to search the document collection.")
        else:
            try:
                with st.spinner("Searching documents..."):
                    results, elapsed = run_document_search(
                        service,
                        cleaned,
                        method=st.session_state.get("search_method", "hybrid"),
                        top_k=st.session_state.get("result_count", 10),
                        operator=st.session_state.get("boolean_operator", "AND"),
                    )
                st.session_state.search_query = cleaned
                st.session_state.results_query_input = cleaned
                st.session_state.search_results = results
                st.session_state.search_elapsed = elapsed
                st.session_state.search_error = None
                st.session_state.active_tab = "All"
                st.session_state.page_mode = "results"
                st.rerun()
            except Exception as exc:
                st.error(f"Search failed: {exc}")

    if rag_clicked:
        cleaned = query.strip()
        if not cleaned:
            st.warning("Enter a question first to ask with RAG.")
        else:
            st.session_state.search_query = cleaned
            st.session_state.results_query_input = cleaned
            st.session_state.active_tab = "RAG Question Answering"
            st.session_state.page_mode = "results"
            try:
                with st.spinner("Retrieving sources and generating an answer..."):
                    output, elapsed = run_rag_query(
                        service,
                        cleaned,
                        top_k=st.session_state.get("rag_top_k", 5),
                    )
                st.session_state.rag_output = output
                st.session_state.rag_query = cleaned
                st.session_state.rag_elapsed = elapsed
                st.session_state.rag_error = None
                st.rerun()
            except Exception as exc:
                st.session_state.rag_output = None
                st.session_state.rag_query = cleaned
                st.session_state.rag_error = str(exc)
                st.rerun()

    _render_feature_highlights()
