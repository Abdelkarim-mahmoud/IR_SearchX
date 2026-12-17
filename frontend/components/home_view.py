"""Home / Landing view for QueryX with real-time as-you-type Auto-Suggest."""

import streamlit as st

from components.navbar import render_home_navbar, render_search_controls
from components.search_box import render_search_box
from icons import (
    brand_html,
    feature_bolt_svg,
    feature_doc_svg,
    feature_layers_svg,
    home_corner_waves_html,
)
from service import (
    compact_html,
    get_suggest_vocab,
    retrieve_related_chunks,
    run_document_search,
    run_rag_query,
)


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
    """Render the complete QueryX Home page with live keystroke Auto-Suggest."""
    st.markdown(home_corner_waves_html(), unsafe_allow_html=True)
    render_home_navbar()

    st.markdown(brand_html(large=True), unsafe_allow_html=True)
    st.markdown(
        '<div class="qx-home-subtitle">Information Retrieval &amp; Question Answering Search Engine</div>',
        unsafe_allow_html=True,
    )

    vocab = get_suggest_vocab(resources)
    box = render_search_box(
        key="home_search_box",
        mode="home",
        vocab=vocab,
        initial_query=st.session_state.get("search_query", ""),
    )

    render_search_controls(service=service, auto_refresh=False, centered=True)

    submit_payload = box.get("submit") if box else None
    if isinstance(submit_payload, dict) and submit_payload.get("ts") != st.session_state.get("_last_home_submit_ts"):
        st.session_state._last_home_submit_ts = submit_payload.get("ts")
        cleaned = str(submit_payload.get("query") or "").strip()
        action = submit_payload.get("action", "search")

        if action == "rag":
            if not cleaned:
                st.warning("Enter a question first to ask with RAG.")
            else:
                st.session_state.search_query = cleaned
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
        else:
            if not cleaned:
                st.warning("Enter a query to search the document collection.")
            else:
                try:
                    with st.spinner("Searching documents and related chunks..."):
                        results, elapsed = run_document_search(
                            service,
                            cleaned,
                            method=st.session_state.get("search_method", "hybrid"),
                            top_k=st.session_state.get("result_count", 10),
                            operator=st.session_state.get("boolean_operator", "AND"),
                        )
                        chunks = retrieve_related_chunks(
                            service,
                            cleaned,
                            top_k=st.session_state.get("rag_top_k", 5),
                        )
                    st.session_state.search_query = cleaned
                    st.session_state.search_results = results
                    st.session_state.search_chunks = chunks
                    st.session_state.search_elapsed = elapsed
                    st.session_state.search_error = None
                    st.session_state.active_tab = "All"
                    st.session_state.page_mode = "results"
                    st.rerun()
                except Exception as exc:
                    st.error(f"Search failed: {exc}")

    _render_feature_highlights()
