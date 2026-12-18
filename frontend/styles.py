"""Theme styles for QueryX matching the reference design, fixed header, and matching footer."""

import streamlit as st


THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  --qx-blue: #0B63F6;
  --qx-blue-hover: #0852D1;
  --qx-blue-soft: #EFF5FF;
  --qx-blue-tint: #E8F1FE;
  --qx-text: #111827;
  --qx-text-secondary: #4B5563;
  --qx-muted: #6B7280;
  --qx-border: #E5E7EB;
  --qx-surface: #FFFFFF;
  --qx-surface-muted: #F3F6FB;
  --qx-link: #1558D6;
}

html, body, [class*="css"] {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
  color: var(--qx-text);
}

.stApp {
  background: #FFFFFF !important;
  overflow-x: hidden;
}

/* Remove default Streamlit header/toolbar/decoration that caused header gaps and overlap */
header[data-testid="stHeader"],
[data-testid="stHeader"],
[data-testid="stDecoration"],
[data-testid="stToolbar"],
#MainMenu,
footer[data-testid="stFooter"],
.stApp > footer {
  display: none !important;
  height: 0 !important;
}

/* Reset Streamlit's large default top block padding */
[data-testid="stMainBlockContainer"],
section.main > div,
.block-container {
  max-width: 1220px !important;
  padding-top: 0.9rem !important;
  padding-bottom: 1.5rem !important;
  padding-left: clamp(1rem, 3.5vw, 2.75rem) !important;
  padding-right: clamp(1rem, 3.5vw, 2.75rem) !important;
  position: relative;
  z-index: 2;
}

/* Decorative corner waves */
.qx-wave-backdrop {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}
.qx-wave-left {
  position: absolute;
  left: -30px;
  bottom: -10px;
  width: min(46vw, 540px);
  height: auto;
}
.qx-wave-right {
  position: absolute;
  right: -30px;
  bottom: -10px;
  width: min(48vw, 560px);
  height: auto;
}

/* Brand Mark */
.qx-brand {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  user-select: none;
  white-space: nowrap;
}
.qx-brand-nav .qx-brand-text {
  font-size: 21px;
  font-weight: 800;
  letter-spacing: -0.03em;
  color: var(--qx-text);
}
.qx-brand-hero {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 14px;
  margin-top: clamp(2rem, 6vh, 4.2rem);
  margin-bottom: 0.45rem;
}
.qx-brand-hero .qx-brand-text {
  font-size: clamp(40px, 5.2vw, 54px);
  font-weight: 800;
  letter-spacing: -0.035em;
  color: var(--qx-text);
  line-height: 1.08;
}
.qx-brand-accent {
  background: linear-gradient(135deg, #2563EB 0%, #0B63F6 55%, #0284C7 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  color: var(--qx-blue);
}

/* Clickable two-tone QueryX brand in Results header */
.st-key-qx_nav_brand_wrap {
  position: relative !important;
  display: inline-flex !important;
  align-items: center !important;
  cursor: pointer !important;
}
.st-key-qx_nav_brand_wrap .stButton {
  position: absolute !important;
  inset: 0 !important;
  z-index: 5 !important;
}
.st-key-qx_nav_brand_wrap .stButton > button {
  width: 100% !important;
  height: 100% !important;
  min-height: 34px !important;
  opacity: 0 !important;
  color: transparent !important;
  font-size: 0 !important;
  cursor: pointer !important;
  padding: 0 !important;
  border: none !important;
}
.st-key-qx_nav_brand_wrap:hover .qx-brand-nav {
  opacity: 0.86;
  transition: opacity 0.15s ease;
}

.qx-home-subtitle {
  text-align: center;
  color: #374151;
  font-size: 15.5px;
  font-weight: 400;
  margin-bottom: 1.85rem;
}

/* Fixed Flex Header Bar (Home Navbar & Results Header) */
.st-key-qx_results_header,
.st-key-qx_results_header > div,
.st-key-qx_results_header [data-testid="stLayoutWrapper"],
.st-key-qx_results_header [data-testid="stLayoutWrapper"] > div,
.st-key-qx_results_header [data-testid="stElementContainer"],
.st-key-qx_results_header [data-testid="stMarkdownContainer"],
.stHorizontalBlock:has(.qx-header-bar),
[data-testid="stLayoutWrapper"]:has(.qx-header-bar) > div {
  align-items: center !important;
  flex-wrap: nowrap !important;
  overflow: visible !important;
  overflow-x: visible !important;
  overflow-y: visible !important;
  scrollbar-width: none !important;
}
.st-key-qx_results_header ::-webkit-scrollbar {
  display: none !important;
}

/* Strip stray margins inside header markdown wrappers for exact vertical centering */
[data-testid="stLayoutWrapper"]:has(.qx-header-bar) [data-testid="stMarkdownContainer"],
[data-testid="stLayoutWrapper"]:has(.qx-pill-marker) [data-testid="stMarkdownContainer"] {
  display: flex !important;
  align-items: center !important;
  margin: 0 !important;
  padding: 0 !important;
}
[data-testid="stLayoutWrapper"]:has(.qx-header-bar) [data-testid="stMarkdownContainer"] p,
[data-testid="stLayoutWrapper"]:has(.qx-pill-marker) [data-testid="stMarkdownContainer"] p {
  margin: 0 !important;
  padding: 0 !important;
  line-height: 1 !important;
  display: flex !important;
  align-items: center !important;
}
[data-testid="stLayoutWrapper"]:has(.qx-pill-marker) [data-testid="stElementContainer"] {
  margin-bottom: 0 !important;
}

/* Header navigation buttons (About, Help) */
button[data-testid="stBaseButton-tertiary"] {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  color: #374151 !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  padding: 0.35rem 0.7rem !important;
  min-height: 36px !important;
  height: 36px !important;
  border-radius: 999px !important;
  white-space: nowrap !important;
}
button[data-testid="stBaseButton-tertiary"]:hover {
  background: #F3F4F6 !important;
  color: var(--qx-text) !important;
}

/* Clickable Brand Button in Results Header (no box, crisp bold QueryX) */
[data-testid="stLayoutWrapper"]:has(.qx-brand-click-marker) button[data-testid="stBaseButton-tertiary"] {
  font-size: 20px !important;
  font-weight: 700 !important;
  letter-spacing: -0.025em !important;
  color: var(--qx-text) !important;
  padding: 0 0.25rem 0 0 !important;
  min-height: 36px !important;
  height: 36px !important;
}
[data-testid="stLayoutWrapper"]:has(.qx-brand-click-marker) button[data-testid="stBaseButton-tertiary"]:hover {
  background: transparent !important;
  color: var(--qx-blue) !important;
}

/* Settings Popover Gear Button (borderless, no extra chevron) */
[data-testid="stPopoverButton"] {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  color: #4B5563 !important;
  border-radius: 999px !important;
  min-height: 36px !important;
  height: 36px !important;
  width: 36px !important;
  padding: 0 !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
}
[data-testid="stPopoverButton"]:hover {
  background: #F3F4F6 !important;
  color: var(--qx-text) !important;
}
[data-testid="stPopoverButton"] span[data-testid="stIconMaterial"]:nth-of-type(2),
[data-testid="stPopoverButton"] svg:nth-of-type(2) {
  display: none !important;
}

/* Compact Search Options Card (Search Method & Number of Results) */
.st-key-qx_controls_home,
.st-key-qx_controls_results {
  background: linear-gradient(180deg, #FAFCFF 0%, #F4F8FF 100%);
  border: 1px solid #E2E8F0;
  border-radius: 16px;
  padding: 0.75rem 1.15rem 0.9rem;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
}
.st-key-qx_controls_home {
  max-width: 580px !important;
  margin: 1.15rem auto 0 !important;
}
.st-key-qx_controls_results {
  max-width: 760px !important;
  margin: 0.1rem 0 0.9rem !important;
}
.st-key-qx_controls_home label p,
.st-key-qx_controls_results label p {
  font-size: 12.5px !important;
  font-weight: 600 !important;
  color: #475569 !important;
  letter-spacing: 0.01em !important;
}
.st-key-qx_controls_home [data-testid="stSelectbox"],
.st-key-qx_controls_home [data-testid="stNumberInput"],
.st-key-qx_controls_results [data-testid="stSelectbox"],
.st-key-qx_controls_results [data-testid="stNumberInput"] {
  margin-bottom: 0 !important;
}
.st-key-qx_controls_home [data-baseweb="select"] > div,
.st-key-qx_controls_results [data-baseweb="select"] > div {
  background: #FFFFFF !important;
  border: 1px solid #DCE3EC !important;
  border-radius: 9999px !important;
  min-height: 40px !important;
  height: 40px !important;
  padding-left: 10px !important;
  padding-right: 10px !important;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03) !important;
  transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
}
.st-key-qx_controls_home [data-baseweb="select"] > div:hover,
.st-key-qx_controls_results [data-baseweb="select"] > div:hover {
  border-color: #BFDBFE !important;
}
.st-key-qx_controls_home [data-testid="stNumberInputContainer"],
.st-key-qx_controls_results [data-testid="stNumberInputContainer"],
.st-key-qx_controls_home [data-testid="stNumberInput"] > div > div,
.st-key-qx_controls_results [data-testid="stNumberInput"] > div > div {
  background: #FFFFFF !important;
  border: 1px solid #DCE3EC !important;
  border-radius: 9999px !important;
  min-height: 40px !important;
  height: 40px !important;
  overflow: hidden !important;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03) !important;
}
.st-key-qx_controls_home [data-testid="stNumberInput"] input,
.st-key-qx_controls_results [data-testid="stNumberInput"] input {
  background: #FFFFFF !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  color: var(--qx-text) !important;
  padding-left: 14px !important;
}
.st-key-qx_controls_home [data-testid="stNumberInput"] button,
.st-key-qx_controls_results [data-testid="stNumberInput"] button {
  background: transparent !important;
  border: none !important;
  color: #475569 !important;
}
.st-key-qx_controls_home [data-testid="stNumberInput"] button:hover,
.st-key-qx_controls_results [data-testid="stNumberInput"] button:hover {
  background: #EFF6FF !important;
  color: var(--qx-blue) !important;
}

/* Allow live Auto-Suggest dropdown from v2 component to float above siblings */
[data-testid="stBidiComponent"],
[data-testid="stElementContainer"]:has([data-testid="stBidiComponent"]),
[data-testid="stLayoutWrapper"]:has([data-testid="stBidiComponent"]) {
  overflow: visible !important;
  position: relative;
  z-index: 40;
}

/* Unified Home Pill Search Bar (keyed container outside form for live auto-suggest) */
.st-key-qx_home_pill {
  max-width: 650px !important;
  margin: 0 auto !important;
  background: #FFFFFF;
  border: 1px solid #DCE3EC;
  border-radius: 9999px;
  padding: 4px 16px;
  min-height: 48px;
  box-shadow: 0 3px 14px rgba(15, 23, 42, 0.06);
  transition: box-shadow 0.18s ease, border-color 0.18s ease;
}
.st-key-qx_home_pill:hover,
.st-key-qx_home_pill:focus-within {
  border-color: #CBD5E1;
  box-shadow: 0 5px 20px rgba(15, 23, 42, 0.09);
}
.st-key-qx_home_pill [data-testid="stTextInput"] > div > div {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding-left: 0 !important;
}
.st-key-qx_home_pill [data-testid="stTextInput"] input {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  font-size: 15px !important;
  color: var(--qx-text) !important;
  padding: 0.5rem 0.25rem !important;
}
.st-key-qx_home_pill [data-testid="stTextInput"] input::placeholder {
  color: #6B7280 !important;
}
.st-key-qx_home_pill [data-testid="stTextInput"],
.st-key-qx_home_pill [data-testid="stElementContainer"] {
  margin-bottom: 0 !important;
}
.st-key-qx_home_pill [data-testid="stMarkdownContainer"],
.st-key-qx_home_pill [data-testid="stMarkdownContainer"] p {
  display: flex !important;
  align-items: center !important;
  margin: 0 !important;
  padding: 0 !important;
  line-height: 1 !important;
}

/* Unified Results Header Pill Search Bar */
div[data-testid="stForm"]:has(.qx-header-search-marker) {
  background: transparent !important;
  border: none !important;
  padding: 0 !important;
  margin: 0 !important;
  width: 100% !important;
  max-width: 640px !important;
}
div[data-testid="stForm"]:has(.qx-header-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-pill-marker) > div {
  background: #FFFFFF;
  border: 1px solid #DCE3EC;
  border-radius: 9999px;
  min-height: 44px;
  padding: 2px 10px 2px 15px;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
  transition: box-shadow 0.18s ease, border-color 0.18s ease;
  align-items: center !important;
  flex-wrap: nowrap !important;
}
div[data-testid="stForm"]:has(.qx-header-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-pill-marker) > div:hover,
div[data-testid="stForm"]:has(.qx-header-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-pill-marker) > div:focus-within {
  border-color: #CBD5E1;
  box-shadow: 0 3px 14px rgba(15, 23, 42, 0.08);
}

/* Clean inner text input inside pill */
[data-testid="stLayoutWrapper"]:has(.qx-pill-marker) [data-testid="stTextInput"] > div > div {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding-left: 0 !important;
}
[data-testid="stLayoutWrapper"]:has(.qx-pill-marker) [data-testid="stTextInput"] input {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  font-size: 15px !important;
  color: var(--qx-text) !important;
  padding: 0.5rem 0.25rem !important;
}
[data-testid="stLayoutWrapper"]:has(.qx-pill-marker) [data-testid="stTextInput"] input::placeholder {
  color: #6B7280 !important;
}
[data-testid="stLayoutWrapper"]:has(.qx-pill-marker) [data-testid="stTextInput"] {
  margin-bottom: 0 !important;
}

.qx-pill-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 36px;
  line-height: 1;
}

.qx-bar-icons {
  display: inline-flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  height: 36px;
  line-height: 1;
}

/* Header Search Pill action buttons (Clear & Blue Search Submit) */
div[data-testid="stForm"]:has(.qx-header-search-marker) div[data-testid="stFormSubmitButton"] button {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  border-radius: 999px !important;
  min-height: 34px !important;
  height: 34px !important;
  min-width: 34px !important;
  padding: 0 0.4rem !important;
  color: #6B7280 !important;
}
div[data-testid="stForm"]:has(.qx-header-search-marker) div[data-testid="stFormSubmitButton"] button:hover {
  background: #EFF6FF !important;
  color: var(--qx-blue) !important;
}
/* Visual flex ordering inside results search pill: [icon][input][clear][mic+lens][submit] */
div[data-testid="stForm"]:has(.qx-header-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-pill-marker) > div > *:nth-child(1) { order: 1; }
div[data-testid="stForm"]:has(.qx-header-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-pill-marker) > div > *:nth-child(2) { order: 2; }
div[data-testid="stForm"]:has(.qx-header-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-pill-marker) > div > *:nth-child(3) { order: 5; }
div[data-testid="stForm"]:has(.qx-header-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-pill-marker) > div > *:nth-child(4) { order: 3; }
div[data-testid="stForm"]:has(.qx-header-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-pill-marker) > div > *:nth-child(5) { order: 4; }
div[data-testid="stForm"]:has(.qx-header-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-pill-marker) > div > *:nth-child(3) button {
  color: var(--qx-blue) !important;
}

/* Home CTA Buttons (Search & Ask with RAG) */
.st-key-qx_home_ctas {
  max-width: 420px !important;
  margin: 1.25rem auto 0 !important;
}
.st-key-qx_home_ctas button {
  border-radius: 9999px !important;
  font-size: 14.5px !important;
  font-weight: 500 !important;
  height: 44px !important;
  min-width: 148px !important;
  padding: 0 1.45rem !important;
  transition: all 0.16s ease !important;
  white-space: nowrap !important;
}
.st-key-qx_home_ctas button[data-testid="stBaseButton-primary"] {
  background: var(--qx-blue) !important;
  color: #FFFFFF !important;
  border: 1px solid var(--qx-blue) !important;
  box-shadow: 0 4px 12px rgba(11, 99, 246, 0.24) !important;
}
.st-key-qx_home_ctas button[data-testid="stBaseButton-primary"]:hover {
  background: var(--qx-blue-hover) !important;
  border-color: var(--qx-blue-hover) !important;
  transform: translateY(-1px);
}
.st-key-qx_home_ctas button[data-testid="stBaseButton-secondary"] {
  background: #F4F7FC !important;
  color: #1F2937 !important;
  border: 1px solid #E2E8F0 !important;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04) !important;
}
.st-key-qx_home_ctas button[data-testid="stBaseButton-secondary"]:hover {
  background: #EAF1FC !important;
  border-color: #CBD5E1 !important;
  color: var(--qx-text) !important;
}
.st-key-qx_home_ctas button[data-testid="stBaseButton-secondary"] span[data-testid="stIconMaterial"] {
  color: var(--qx-blue) !important;
}

/* Auto-Suggest suggestion chips */
.st-key-qx_home_suggestions {
  max-width: 650px !important;
  margin: 0.75rem auto 0 !important;
}
.st-key-qx_results_suggestions {
  max-width: 760px !important;
  margin: 0.1rem 0 0.7rem !important;
}
.qx-suggest-label {
  font-size: 12px;
  font-weight: 600;
  color: #6B7280;
  margin-bottom: 0.25rem;
}
.st-key-qx_home_suggestions .stButton > button,
.st-key-qx_results_suggestions .stButton > button {
  background: #F8FAFC !important;
  border: 1px solid #E2E8F0 !important;
  border-radius: 999px !important;
  color: #374151 !important;
  font-size: 12.8px !important;
  padding: 0.28rem 0.85rem !important;
  min-height: 32px !important;
  height: 32px !important;
  white-space: nowrap !important;
}
.st-key-qx_home_suggestions .stButton > button:hover,
.st-key-qx_results_suggestions .stButton > button:hover {
  background: #EFF6FF !important;
  border-color: #BFDBFE !important;
  color: var(--qx-blue) !important;
}

/* Feature Highlights Row on Home */
.qx-features-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 2rem;
  max-width: 820px;
  margin: 2.9rem auto 2.5rem;
  padding: 0 0.5rem;
}
.qx-feature-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
}
.qx-feature-icon {
  flex-shrink: 0;
  margin-top: 2px;
}
.qx-feature-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--qx-text);
  margin-bottom: 3px;
}
.qx-feature-desc {
  font-size: 12.5px;
  line-height: 1.45;
  color: var(--qx-muted);
}

/* Results Underline Tabs */
.qx-tabs-divider {
  border-bottom: 1px solid var(--qx-border);
  margin-top: 0.2rem;
  margin-bottom: 1.15rem;
}
[data-testid="stLayoutWrapper"]:has(.qx-tabs-marker) .stButton > button {
  background: transparent !important;
  border: none !important;
  border-bottom: 2.5px solid transparent !important;
  border-radius: 0 !important;
  box-shadow: none !important;
  color: #4B5563 !important;
  font-size: 13.5px !important;
  font-weight: 500 !important;
  padding: 0.5rem 0.65rem 0.6rem !important;
  min-height: 38px !important;
  white-space: nowrap !important;
}
[data-testid="stLayoutWrapper"]:has(.qx-tabs-marker) .stButton > button:hover {
  color: var(--qx-text) !important;
  background: transparent !important;
}
[data-testid="stLayoutWrapper"]:has(.qx-tabs-marker) .stButton > button[kind="primary"] {
  color: var(--qx-blue) !important;
  border-bottom: 2.5px solid var(--qx-blue) !important;
  font-weight: 600 !important;
}

/* Results Meta & Result Cards */
.qx-results-wrap {
  max-width: 760px;
}
.qx-results-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  color: var(--qx-muted);
  font-size: 13px;
  margin: 0.15rem 0 1.35rem;
}
.qx-method-chip {
  display: inline-flex;
  align-items: center;
  padding: 2px 9px;
  border-radius: 999px;
  background: #F1F5F9;
  color: #475569;
  font-size: 11.5px;
  font-weight: 500;
}

.qx-result-card {
  margin-bottom: 1.65rem;
  padding-bottom: 0.2rem;
}
.qx-result-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 4px;
}
.qx-result-crumb-row {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.qx-result-icon-box {
  width: 24px;
  height: 24px;
  border-radius: 6px;
  background: #F3F6FB;
  border: 1px solid #E5E7EB;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.qx-result-crumb {
  font-size: 13px;
  color: #374151;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.qx-result-badge {
  flex-shrink: 0;
  padding: 2px 10px;
  border-radius: 999px;
  background: #F3F4F6;
  border: 1px solid #E5E7EB;
  color: #4B5563;
  font-size: 11.5px;
  font-weight: 500;
}
.qx-result-title {
  display: inline-block;
  color: var(--qx-link) !important;
  font-size: 19px;
  font-weight: 600;
  line-height: 1.32;
  text-decoration: none !important;
  margin: 2px 0 5px;
}
.qx-result-title:hover {
  text-decoration: underline !important;
}
.qx-result-snippet {
  color: #4B5563;
  font-size: 13.8px;
  line-height: 1.58;
}
.qx-result-snippet strong {
  color: #1F2937;
  font-weight: 600;
}
.qx-result-score {
  color: #9CA3AF;
  font-size: 12px;
  margin-left: 6px;
}

/* Related Chunks Panel alongside Search Results */
.qx-chunks-panel {
  background: linear-gradient(180deg, #FAFCFF 0%, #FFFFFF 100%);
  border: 1px solid #E2E8F0;
  border-radius: 16px;
  padding: 1rem 1.1rem;
  box-shadow: 0 3px 14px rgba(15, 23, 42, 0.04);
}
.qx-chunks-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 0.75rem;
  padding-bottom: 0.6rem;
  border-bottom: 1px solid #E5E7EB;
}
.qx-chunks-title {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 14.5px;
  font-weight: 600;
  color: var(--qx-text);
}
.qx-chunks-count {
  font-size: 12px;
  font-weight: 600;
  color: var(--qx-blue);
  background: #EFF6FF;
  padding: 2px 8px;
  border-radius: 999px;
}
.qx-chunk-card {
  padding: 0.7rem 0;
  border-bottom: 1px solid #EEF2F6;
}
.qx-chunk-card:last-child {
  border-bottom: none;
  padding-bottom: 0.1rem;
}
.qx-chunk-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 3px;
}
.qx-chunk-source {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 600;
  color: #374151;
}
.qx-chunk-score {
  font-size: 11.5px;
  color: #6B7280;
  background: #F3F4F6;
  padding: 1px 7px;
  border-radius: 999px;
}
.qx-chunk-doc-title {
  display: block;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--qx-link) !important;
  text-decoration: none !important;
  margin-bottom: 4px;
  line-height: 1.35;
}
.qx-chunk-doc-title:hover {
  text-decoration: underline !important;
}
.qx-chunk-text {
  font-size: 12.8px;
  line-height: 1.52;
  color: #4B5563;
}
.qx-chunk-text strong {
  color: #111827;
  font-weight: 600;
}

/* RAG Dedicated Question Search Box */
div[data-testid="stForm"]:has(.qx-rag-search-marker) {
  background: linear-gradient(180deg, #FAFCFF 0%, #F4F8FF 100%) !important;
  border: 1px solid #E2E8F0 !important;
  border-radius: 16px !important;
  padding: 0.95rem 1.1rem 1rem !important;
  max-width: 780px !important;
  margin: 0.25rem 0 1.15rem !important;
  box-shadow: 0 3px 14px rgba(15, 23, 42, 0.04) !important;
}
.qx-rag-box-heading {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13.5px;
  font-weight: 600;
  color: #1F2937;
  margin-bottom: 0.55rem;
}
div[data-testid="stForm"]:has(.qx-rag-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-rag-pill-marker) > div {
  background: #FFFFFF;
  border: 1px solid #DCE3EC;
  border-radius: 9999px;
  padding: 3px 6px 3px 14px;
  min-height: 46px;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  align-items: center !important;
  flex-wrap: nowrap !important;
}
div[data-testid="stForm"]:has(.qx-rag-search-marker) [data-testid="stLayoutWrapper"]:has(.qx-rag-pill-marker) > div:focus-within {
  border-color: #93C5FD;
  box-shadow: 0 3px 14px rgba(11, 99, 246, 0.1);
}
div[data-testid="stForm"]:has(.qx-rag-search-marker) [data-testid="stTextInput"] > div > div {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding-left: 0 !important;
}
div[data-testid="stForm"]:has(.qx-rag-search-marker) [data-testid="stTextInput"] input {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  font-size: 14.8px !important;
  color: var(--qx-text) !important;
  padding: 0.45rem 0.25rem !important;
}
div[data-testid="stForm"]:has(.qx-rag-search-marker) [data-testid="stTextInput"],
div[data-testid="stForm"]:has(.qx-rag-search-marker) [data-testid="stElementContainer"] {
  margin-bottom: 0 !important;
}
div[data-testid="stForm"]:has(.qx-rag-search-marker) [data-testid="stMarkdownContainer"],
div[data-testid="stForm"]:has(.qx-rag-search-marker) [data-testid="stMarkdownContainer"] p {
  display: flex !important;
  align-items: center !important;
  margin: 0 !important;
  padding: 0 !important;
  line-height: 1 !important;
}
div[data-testid="stForm"]:has(.qx-rag-search-marker) div[data-testid="stFormSubmitButton"] button {
  background: var(--qx-blue) !important;
  color: #FFFFFF !important;
  border: 1px solid var(--qx-blue) !important;
  border-radius: 9999px !important;
  height: 38px !important;
  min-height: 38px !important;
  padding: 0 1.15rem !important;
  font-size: 13.8px !important;
  font-weight: 500 !important;
  white-space: nowrap !important;
  box-shadow: 0 2px 8px rgba(11, 99, 246, 0.2) !important;
}
div[data-testid="stForm"]:has(.qx-rag-search-marker) div[data-testid="stFormSubmitButton"] button:hover {
  background: var(--qx-blue-hover) !important;
  border-color: var(--qx-blue-hover) !important;
}

/* RAG Answer Card */
.qx-rag-card {
  max-width: 780px;
  background: linear-gradient(180deg, #FAFCFF 0%, #FFFFFF 100%);
  border: 1px solid #E2E8F0;
  border-radius: 14px;
  box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
  overflow: hidden;
  margin-top: 0.4rem;
}
.qx-rag-body {
  padding: 1.25rem 1.45rem 1.15rem;
}
.qx-rag-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 0.75rem;
}
.qx-rag-title {
  font-size: 15.5px;
  font-weight: 600;
  color: var(--qx-text);
}
.qx-rag-answer {
  font-size: 14.8px;
  line-height: 1.68;
  color: #1F2937;
  white-space: pre-wrap;
}
.qx-citation-pill {
  display: inline-block;
  padding: 0 6px;
  margin: 0 1px;
  border-radius: 999px;
  background: #EFF6FF;
  color: #1D4ED8;
  font-size: 12px;
  font-weight: 600;
}
.qx-rag-sources-header {
  background: #F8FAFC;
  border-top: 1px solid #E5E7EB;
  padding: 0.75rem 1.45rem;
  font-size: 13.5px;
  font-weight: 600;
  color: #111827;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.qx-rag-source-row {
  background: #F8FAFC;
  border-top: 1px solid #EEF2F6;
  padding: 0.75rem 1.45rem;
  display: flex;
  align-items: flex-start;
  gap: 11px;
}
.qx-rag-source-icon {
  margin-top: 2px;
  flex-shrink: 0;
}
.qx-rag-source-title {
  font-size: 13.8px;
  font-weight: 600;
  color: var(--qx-text);
  text-decoration: none;
  display: block;
  margin-bottom: 2px;
}
.qx-rag-source-title:hover {
  color: var(--qx-blue);
  text-decoration: underline;
}
.qx-rag-source-meta {
  font-size: 12.5px;
  color: var(--qx-muted);
}

/* Info Cards */
.qx-info-card {
  max-width: 780px;
  background: #FFFFFF;
  border: 1px solid #E5E7EB;
  border-radius: 14px;
  padding: 1.4rem 1.5rem;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
  margin-bottom: 1rem;
}
.qx-info-card h3 {
  margin: 0 0 0.6rem;
  font-size: 18px;
  font-weight: 600;
  color: var(--qx-text);
}
.qx-info-card p, .qx-info-card li {
  font-size: 14px;
  line-height: 1.6;
  color: #4B5563;
}

/* Matching QueryX Footer */
.qx-footer {
  margin-top: 3rem;
  padding: 1.15rem 1.35rem;
  background: linear-gradient(180deg, rgba(248, 250, 255, 0.92) 0%, rgba(241, 246, 255, 0.95) 100%);
  border: 1px solid #E2E8F0;
  border-radius: 16px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
}
.qx-footer-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.qx-footer-brand {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 15px;
  font-weight: 700;
  color: var(--qx-text);
}
.qx-footer-sep {
  color: #CBD5E1;
}
.qx-footer-tagline {
  font-size: 12.8px;
  color: var(--qx-muted);
}
.qx-footer-right {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.qx-footer-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 999px;
  background: #FFFFFF;
  border: 1px solid #DCE3EC;
  color: #475569;
  font-size: 12px;
  font-weight: 500;
}
.qx-footer-copy {
  font-size: 12.5px;
  color: #6B7280;
}

/* Responsive adjustments */
@media (max-width: 780px) {
  .qx-features-grid {
    grid-template-columns: 1fr;
    gap: 1.15rem;
    margin-top: 2rem;
  }
  .qx-brand-hero {
    margin-top: 1.5rem;
  }
  .qx-result-title {
    font-size: 17px;
  }
  .qx-footer {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
"""


def apply_theme() -> None:
    """Inject the QueryX theme stylesheet."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)
