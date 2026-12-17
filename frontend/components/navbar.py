"""Fixed flex navigation headers, settings popover, search controls, and underline tabs."""

import streamlit as st

from icons import (
    avatar_svg,
    brand_html,
    lens_icon_svg,
    logo_svg,
    mic_icon_svg,
    search_icon_svg,
)
from service import METHOD_LABELS, SEARCH_METHODS, run_document_search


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


def _clear_query_callback() -> None:
    st.session_state.search_query = ""
    st.session_state.results_query_input = ""
    st.session_state.home_query_input = ""


def render_results_header() -> tuple[str, bool]:
    """
    Fixed single-row results header:
    Clickable QueryX brand + unified pill search bar + Settings + Avatar.
    Returns (query_text, submitted).
    """
    submitted = False
    query_val = st.session_state.get("search_query", "")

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
                st.session_state.home_query_input = st.session_state.get("search_query", "")
                st.rerun()

        # Center Pill Search Bar
        with st.container(width="stretch", vertical_alignment="center"):
            with st.form("header_search_form", clear_on_submit=False):
                st.markdown('<span class="qx-header-search-marker"></span>', unsafe_allow_html=True)
                with st.container(
                    horizontal=True,
                    vertical_alignment="center",
                    wrap=False,
                    gap="xsmall",
                ):
                    st.markdown(
                        f'<span class="qx-pill-marker"></span>'
                        f'<div class="qx-pill-icon">{search_icon_svg("#0B63F6", 18)}</div>',
                        unsafe_allow_html=True,
                        width="content",
                    )
                    query_val = st.text_input(
                        "Search",
                        key="results_query_input",
                        placeholder="Search for documents, topics, or ask a question...",
                        label_visibility="collapsed",
                    )
                    submitted = st.form_submit_button(
                        "",
                        icon=":material/search:",
                        key="header_submit_btn",
                        help="Run search",
                        type="tertiary",
                    )
                    st.form_submit_button(
                        "",
                        icon=":material/close:",
                        key="header_clear_btn",
                        help="Clear query",
                        type="tertiary",
                        on_click=_clear_query_callback,
                    )
                    st.markdown(
                        f'<div class="qx-bar-icons">{mic_icon_svg(17)}{lens_icon_svg(17)}</div>',
                        unsafe_allow_html=True,
                        width="content",
                    )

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

    return query_val, submitted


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
