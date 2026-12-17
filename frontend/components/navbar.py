"""Fixed flex navigation headers, settings popover, search controls, and underline tabs."""

import streamlit as st

from components.search_box import render_search_box
from icons import (
    avatar_svg,
    brand_html,
    logo_svg,
)
from service import (
    METHOD_LABELS,
    SEARCH_METHODS,
    get_suggest_vocab,
    get_suggestions,
    retrieve_related_chunks,
    run_document_search,
)


def render_settings_popover() -> None:
    """Render RAG & display preferences inside the header gear popover."""
    with st.popover("", type="tertiary", icon=":material/settings:", help="RAG & Display Settings"):
        st.markdown("##### RAG Settings")
        st.number_input(
            "Retrieved Sources (Top-K)",
            min_value=1,
            max_value=15,
            key="rag_top_k",
        )
        st.checkbox(
            "Expand cited sources",
            key="rag_sources_expanded",
        )


def render_search_controls(service=None, auto_refresh: bool = False, centered: bool = False) -> None:
    """
    Visible Search Method, Number of Results, and Boolean Operator controls.
    When auto_refresh=True and a query is active, changing controls re-runs search immediately.
    """
    def _on_control_change() -> None:
        if not auto_refresh or service is None:
            return
        query = st.session_state.get("search_query", "").strip()
        if not query:
            return
        try:
            results, elapsed = run_document_search(
                service,
                query,
                method=st.session_state.get("search_method", "hybrid"),
                top_k=st.session_state.get("result_count", 10),
                operator=st.session_state.get("boolean_operator", "AND"),
            )
            st.session_state.search_results = results
            st.session_state.search_chunks = retrieve_related_chunks(
                service,
                query,
                top_k=st.session_state.get("rag_top_k", 5),
            )
            st.session_state.search_elapsed = elapsed
            st.session_state.search_error = None
        except Exception as exc:
            st.session_state.search_error = str(exc)

    container_key = "qx_controls_home" if centered else "qx_controls_results"
    is_boolean = st.session_state.get("search_method", "hybrid") == "boolean"

    with st.container(key=container_key):
        if is_boolean:
            col_method, col_count, col_op = st.columns([1.55, 1.0, 0.95], vertical_alignment="bottom")
        else:
            col_method, col_count = st.columns([1.75, 1.0], vertical_alignment="bottom")
            col_op = None

        with col_method:
            st.selectbox(
                "Search Method",
                SEARCH_METHODS,
                format_func=lambda m: METHOD_LABELS[m],
                key="search_method",
                on_change=_on_control_change,
            )
        with col_count:
            st.number_input(
                "Number of Results",
                min_value=1,
                max_value=50,
                key="result_count",
                on_change=_on_control_change,
            )
        if col_op is not None:
            with col_op:
                st.selectbox(
                    "Boolean Operator",
                    ["AND", "OR", "NOT"],
                    key="boolean_operator",
                    on_change=_on_control_change,
                )


def render_home_navbar() -> None:
    """Home page top navbar: QueryX brand on left; About, Help, Settings, Avatar on right."""
    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        wrap=False,
    ):
        st.markdown(
            '<span class="qx-header-bar"></span>' + brand_html(large=False),
            unsafe_allow_html=True,
            width="content",
        )

        with st.container(
            horizontal=True,
            width="content",
            vertical_alignment="center",
            wrap=False,
            gap="small",
        ):
            if st.button("About", key="nav_home_about", type="tertiary", wrap=False):
                st.session_state.page_mode = "results"
                st.session_state.active_tab = "About"
                st.rerun()
            if st.button("Help", key="nav_home_help", type="tertiary", wrap=False):
                st.session_state.page_mode = "help"
                st.rerun()
            render_settings_popover()
            st.markdown(
                f'<div style="display:flex;align-items:center;">{avatar_svg(32)}</div>',
                unsafe_allow_html=True,
                width="content",
            )


def render_results_header(resources: dict) -> tuple[str, bool, bool]:
    """
    Fixed single-row results header:
    Clickable QueryX brand + live Auto-Suggest search bar + Settings + Avatar.
    Returns (query_text, submitted, cleared).
    """
    submitted = False
    cleared = False
    query_val = st.session_state.get("search_query", "")
    vocab = get_suggest_vocab(resources)

    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        wrap=False,
        gap="medium",
    ):
        # Brand cluster (borderless tertiary button + crisp magnifying glass icon)
        with st.container(
            horizontal=True,
            width="content",
            vertical_alignment="center",
            wrap=False,
            gap="xsmall",
        ):
            st.markdown(
                f'<span class="qx-header-bar"></span><span class="qx-brand-click-marker"></span>'
                f'<div style="display:flex;align-items:center;">{logo_svg(26)}</div>',
                unsafe_allow_html=True,
                width="content",
            )
            if st.button("QueryX", key="brand_to_home", type="tertiary", help="Back to Home", wrap=False):
                st.session_state.page_mode = "home"
                st.rerun()

        # Center Pill Search Bar with Live Word Auto-Suggest
        with st.container(width="stretch", vertical_alignment="center"):
            box = render_search_box(
                key="header_search_box",
                mode="header",
                vocab=vocab,
                initial_query=query_val,
            )
            submit_payload = box.get("submit") if box else None
            if isinstance(submit_payload, dict) and submit_payload.get("ts") != st.session_state.get("_last_header_submit_ts"):
                st.session_state._last_header_submit_ts = submit_payload.get("ts")
                query_val = str(submit_payload.get("query") or "")
                submitted = True
            clear_payload = box.get("cleared") if box else None
            if isinstance(clear_payload, dict) and clear_payload.get("ts") != st.session_state.get("_last_header_clear_ts"):
                st.session_state._last_header_clear_ts = clear_payload.get("ts")
                cleared = True

        # Right Actions Cluster
        with st.container(
            horizontal=True,
            width="content",
            vertical_alignment="center",
            wrap=False,
            gap="small",
        ):
            render_settings_popover()
            st.markdown(
                f'<div style="display:flex;align-items:center;">{avatar_svg(32)}</div>',
                unsafe_allow_html=True,
                width="content",
            )

    return query_val, submitted, cleared


def render_navigation_tabs() -> str:
    """Render underline tabs: All | Document Search | RAG Question Answering | About."""
    tabs = ["All", "Document Search", "RAG Question Answering", "About"]
    current = st.session_state.get("active_tab", "All")
    if current not in tabs:
        current = "All"

    with st.container(horizontal=True, width="content", vertical_alignment="center", wrap=False, gap="small"):
        st.markdown('<span class="qx-tabs-marker"></span>', unsafe_allow_html=True, width="content")
        for tab_name in tabs:
            btn_type = "primary" if current == tab_name else "secondary"
            if st.button(tab_name, key=f"tab_btn_{tab_name}", type=btn_type, wrap=False):
                st.session_state.active_tab = tab_name
                st.rerun()

    st.markdown('<div class="qx-tabs-divider"></div>', unsafe_allow_html=True)
    return current


def render_results_suggestions(service, resources: dict, query: str) -> None:
    """Show clickable Auto-Suggest pills on the Results page for quick query refinement."""
    cleaned = (query or "").strip()
    if not cleaned:
        return
    suggestions = [s for s in get_suggestions(cleaned, resources, limit=6) if s.lower() != cleaned.lower()]
    if not suggestions:
        return

    def _run_suggested_query(suggested: str) -> None:
        st.session_state.search_query = suggested
        try:
            results, elapsed = run_document_search(
                service,
                suggested,
                method=st.session_state.get("search_method", "hybrid"),
                top_k=st.session_state.get("result_count", 10),
                operator=st.session_state.get("boolean_operator", "AND"),
            )
            st.session_state.search_results = results
            st.session_state.search_chunks = retrieve_related_chunks(
                service,
                suggested,
                top_k=st.session_state.get("rag_top_k", 5),
            )
            st.session_state.search_elapsed = elapsed
            st.session_state.search_error = None
        except Exception as exc:
            st.session_state.search_error = str(exc)

    with st.container(key="qx_results_suggestions"):
        st.markdown('<div class="qx-suggest-label">Related Suggestions</div>', unsafe_allow_html=True)
        with st.container(horizontal=True, vertical_alignment="center", wrap=True, gap="small"):
            for idx, suggestion in enumerate(suggestions):
                st.button(
                    suggestion,
                    key=f"res_sugg_{idx}",
                    wrap=False,
                    on_click=_run_suggested_query,
                    args=(suggestion,),
                )
