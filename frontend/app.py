"""QueryX — Modular Streamlit Frontend Entry Point."""

import sys
from pathlib import Path

import streamlit as st

FRONTEND_DIR = Path(__file__).resolve().parent
if str(FRONTEND_DIR) not in sys.path:
    sys.path.insert(0, str(FRONTEND_DIR))

from components.footer import render_footer
from components.home_view import render_home_view
from components.info_views import render_about_view, render_help_view
from components.navbar import (
    render_navigation_tabs,
    render_results_header,
    render_search_controls,
)
from components.rag_view import render_rag_view
from components.results_view import render_results_view
from service import (
    execute_search_bundle,
    initialize_system,
    run_rag_query,
)
from styles import apply_theme


def _init_session_state() -> None:
    defaults = {
        "page_mode": "home",
        "active_tab": "All",
        "search_query": "",
        "search_method": "hybrid",
        "result_count": 10,
        "boolean_operator": "AND",
        "rag_top_k": 5,
        "search_results": None,
        "search_chunks": [],
        "search_elapsed": None,
        "search_error": None,
        "rag_output": None,
        "rag_query": "",
        "rag_elapsed": None,
        "rag_error": None,
        "rag_sources_expanded": True,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _handle_results_submission(service, query_text: str, active_tab: str) -> None:
    cleaned = query_text.strip()
    if not cleaned:
        st.warning("Enter a query or question first.")
        return

    st.session_state.search_query = cleaned
    st.session_state["_auto_spelling_key"] = None

    if active_tab == "RAG Question Answering":
        try:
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
        try:
            results, chunks, elapsed = execute_search_bundle(
                service,
                cleaned,
                method=st.session_state.get("search_method", "hybrid"),
                top_k=st.session_state.get("result_count", 10),
                operator=st.session_state.get("boolean_operator", "AND"),
            )
            st.session_state.search_results = results
            st.session_state.search_chunks = chunks
            st.session_state.search_elapsed = elapsed
            st.session_state.search_error = None
            if active_tab == "About":
                st.session_state.active_tab = "All"
            st.rerun()
        except Exception as exc:
            st.session_state.search_error = str(exc)
            st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="QueryX",
        page_icon="🔎",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    apply_theme()
    _init_session_state()

    try:
        service, resources, doc_lookup = initialize_system()
    except Exception as exc:
        st.error(f"Search could not be initialized: {exc}")
        st.stop()

    mode = st.session_state.get("page_mode", "home")

    if mode == "home":
        render_home_view(service, resources)
        render_footer(resources)
        return

    if mode == "help":
        render_help_view()
        render_footer(resources)
        return

    query_text, submitted, cleared = render_results_header(resources)
    active_tab = render_navigation_tabs()

    if cleared:
        st.session_state.search_query = ""
        st.rerun()

    if submitted:
        _handle_results_submission(service, query_text, active_tab)

    if st.session_state.get("search_error"):
        st.error(f"Search failed: {st.session_state.search_error}")

    if active_tab in ("All", "Document Search"):
        from frontend.service import get_spelling_suggestion

        current_query = st.session_state.get("search_query", "")
        suggestion = get_spelling_suggestion(current_query, resources)

        display_query = current_query

        if suggestion:
            auto_key = (
                current_query,
                suggestion,
                st.session_state.get("search_method", "hybrid"),
                st.session_state.get("result_count", 10),
            )

            if st.session_state.get("_auto_spelling_key") != auto_key:
                try:
                    corrected_results, corrected_chunks, corrected_elapsed = (
                        execute_search_bundle(
                            service,
                            suggestion,
                            method=st.session_state.get("search_method", "hybrid"),
                            top_k=st.session_state.get("result_count", 10),
                            operator=st.session_state.get("boolean_operator", "AND"),
                        )
                    )

                    st.session_state.search_results = corrected_results
                    st.session_state.search_chunks = corrected_chunks
                    st.session_state.search_elapsed = corrected_elapsed
                    st.session_state.search_error = None
                    st.session_state["_auto_spelling_key"] = auto_key
                    display_query = suggestion

                except Exception as exc:
                    st.session_state.search_error = str(exc)
                    st.session_state["_auto_spelling_key"] = auto_key

            else:
                display_query = suggestion

            st.markdown(
                """
                <style>
                div.st-key-apply_spelling_correction button {
                    width: 100%;
                    min-height: 64px;
                    background-color: #17263B !important;
                    color: #45A5E8 !important;
                    border: none !important;
                    border-radius: 12px !important;
                    text-align: left !important;
                    justify-content: flex-start !important;
                    padding: 16px 24px !important;
                    box-shadow: none !important;
                    cursor: pointer !important;
                }

                div.st-key-apply_spelling_correction button:hover,
                div.st-key-apply_spelling_correction button:focus,
                div.st-key-apply_spelling_correction button:active {
                    background-color: #17263B !important;
                    color: #45A5E8 !important;
                    border: none !important;
                    box-shadow: none !important;
                }

                div.st-key-apply_spelling_correction button p {
                    color: #45A5E8 !important;
                    font-size: 17px !important;
                    font-weight: 600 !important;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                f"Did you mean: {suggestion}?",
                key="apply_spelling_correction",
                use_container_width=True,
            ):
                try:
                    corrected_results, corrected_chunks, corrected_elapsed = (
                        execute_search_bundle(
                            service,
                            suggestion,
                            method=st.session_state.get("search_method", "hybrid"),
                            top_k=st.session_state.get("result_count", 10),
                            operator=st.session_state.get("boolean_operator", "AND"),
                        )
                    )

                    st.session_state.search_query = suggestion
                    st.session_state.search_results = corrected_results
                    st.session_state.search_chunks = corrected_chunks
                    st.session_state.search_elapsed = corrected_elapsed
                    st.session_state.search_error = None
                    st.rerun()

                except Exception as exc:
                    st.session_state.search_error = str(exc)
                    st.rerun()

        render_search_controls(service=service, auto_refresh=True, centered=False)
        render_results_view(
            results=st.session_state.get("search_results") or [],
            query=display_query,
            doc_lookup=doc_lookup,
            method=st.session_state.get("search_method", "hybrid"),
            elapsed=st.session_state.get("search_elapsed"),
            chunks=st.session_state.get("search_chunks") or [],
        )
    elif active_tab == "RAG Question Answering":
        render_rag_view(service, doc_lookup)
    elif active_tab == "About":
        render_about_view(resources)

    render_footer(resources)


if __name__ == "__main__":
    main()
