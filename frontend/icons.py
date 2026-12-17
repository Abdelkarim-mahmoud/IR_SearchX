"""Reusable inline SVG icons and decorative vector accents for QueryX."""

import re


def _one_line(svg: str) -> str:
    collapsed = " ".join(line.strip() for line in svg.splitlines() if line.strip())
    return re.sub(r">\s+<", "><", collapsed).strip()


def logo_svg(size: int = 44) -> str:
    """Clear, high-contrast blue magnifying glass search mark for QueryX."""
    return _one_line(
        f"""
        <svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <circle cx="20.5" cy="20.5" r="13.5" fill="#EFF6FF" stroke="#0B63F6" stroke-width="4.5"/>
          <path d="M15.4 15.2C17.1 13.4 19.6 12.6 22.1 13" stroke="#60A5FA" stroke-width="2.4" stroke-linecap="round"/>
          <path d="M30.5 30.5L41.5 41.5" stroke="#0B63F6" stroke-width="5" stroke-linecap="round"/>
        </svg>
        """
    )


def brand_html(large: bool = False) -> str:
    """Render the QueryX brand mark + wordmark."""
    if large:
        return (
            '<div class="qx-brand qx-brand-hero">'
            f'{logo_svg(52)}'
            '<span class="qx-brand-text">Query<span class="qx-brand-accent">X</span></span>'
            '</div>'
        )
    return (
        '<div class="qx-brand qx-brand-nav">'
        f'{logo_svg(26)}'
        '<span class="qx-brand-text">Query<span class="qx-brand-accent">X</span></span>'
        '</div>'
    )


def search_icon_svg(color: str = "#4B5563", size: int = 19) -> str:
    """Clear magnifying glass search icon."""
    return _one_line(
        f"""
        <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <circle cx="11" cy="11" r="7.5"/>
          <path d="M20.5 20.5L16.4 16.4"/>
        </svg>
        """
    )


def mic_icon_svg(size: int = 18) -> str:
    """Four-color microphone icon matching the search bar."""
    return _one_line(
        f"""
        <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <rect x="9" y="2.5" width="6" height="11" rx="3" fill="#4285F4"/>
          <path d="M5.5 11.5C5.5 15.09 8.41 18 12 18C15.59 18 18.5 15.09 18.5 11.5" stroke="#FBBC05" stroke-width="2.1" stroke-linecap="round"/>
          <path d="M12 18C14.7 18 17.02 16.35 18 14" stroke="#EA4335" stroke-width="2.1" stroke-linecap="round"/>
          <path d="M12 18V21.5" stroke="#34A853" stroke-width="2.2" stroke-linecap="round"/>
        </svg>
        """
    )


def lens_icon_svg(size: int = 18) -> str:
    """Four-color visual/lens search icon matching the search bar."""
    return _one_line(
        f"""
        <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <path d="M7 4H9.5M4 9.5V7C4 5.34 5.34 4 7 4" stroke="#EA4335" stroke-width="2.1" stroke-linecap="round"/>
          <path d="M14.5 4H17C18.66 4 20 5.34 20 7V9.5" stroke="#FBBC05" stroke-width="2.1" stroke-linecap="round"/>
          <path d="M20 14.5V17C20 18.66 18.66 20 17 20H14.5" stroke="#4285F4" stroke-width="2.1" stroke-linecap="round"/>
          <path d="M9.5 20H7C5.34 20 4 18.66 4 17V14.5" stroke="#34A853" stroke-width="2.1" stroke-linecap="round"/>
          <circle cx="12" cy="12" r="3" fill="#4285F4"/>
          <circle cx="17.2" cy="17.2" r="1.3" fill="#34A853"/>
        </svg>
        """
    )


def sparkle_icon_svg(color: str = "#0B63F6", size: int = 18) -> str:
    """Four-point RAG sparkle icon."""
    return _one_line(
        f"""
        <svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <path d="M12 2.5L14.2 9.2L21 11.5L14.2 13.8L12 20.5L9.8 13.8L3 11.5L9.8 9.2L12 2.5Z" stroke="{color}" stroke-width="1.8" stroke-linejoin="round" fill="#E8F1FE"/>
          <circle cx="18.5" cy="5.5" r="1.2" fill="{color}"/>
        </svg>
        """
    )


def avatar_svg(size: int = 32) -> str:
    return _one_line(
        f"""
        <svg width="{size}" height="{size}" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <defs>
            <linearGradient id="qxAvatarGrad" x1="0" y1="0" x2="36" y2="36" gradientUnits="userSpaceOnUse">
              <stop stop-color="#3B82F6"/>
              <stop offset="1" stop-color="#1D4ED8"/>
            </linearGradient>
          </defs>
          <circle cx="18" cy="18" r="17" fill="url(#qxAvatarGrad)" stroke="#DBEAFE" stroke-width="1.5"/>
          <circle cx="18" cy="13.5" r="5" fill="#FFFFFF"/>
          <path d="M9.5 28.5C11.2 24.3 14.3 22.5 18 22.5C21.7 22.5 24.8 24.3 26.5 28.5" fill="#FFFFFF"/>
        </svg>
        """
    )


def feature_doc_svg() -> str:
    return _one_line(
        """
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <path d="M14 2.5H7.5C6.12 2.5 5 3.62 5 5V19C5 20.38 6.12 21.5 7.5 21.5H16.5C17.88 21.5 19 20.38 19 19V7.5L14 2.5Z" fill="#EFF6FF" stroke="#0B63F6" stroke-width="1.8" stroke-linejoin="round"/>
          <path d="M14 2.5V7.5H19" stroke="#0B63F6" stroke-width="1.8" stroke-linejoin="round"/>
          <path d="M8.5 12H15.5M8.5 15.5H13.5" stroke="#0B63F6" stroke-width="1.7" stroke-linecap="round"/>
        </svg>
        """
    )


def feature_layers_svg() -> str:
    return _one_line(
        """
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <path d="M12 3L3.5 7.5L12 12L20.5 7.5L12 3Z" fill="#DBEAFE" stroke="#0B63F6" stroke-width="1.8" stroke-linejoin="round"/>
          <path d="M3.5 12L12 16.5L20.5 12" stroke="#0B63F6" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M3.5 16.5L12 21L20.5 16.5" stroke="#0B63F6" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        """
    )


def feature_bolt_svg() -> str:
    return _one_line(
        """
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <circle cx="12" cy="12" r="9.5" fill="#EFF6FF" stroke="#60A5FA" stroke-width="1.5"/>
          <path d="M13 6L8.2 12.8H12L11 18L15.8 11.2H12L13 6Z" fill="#DBEAFE" stroke="#0B63F6" stroke-width="1.6" stroke-linejoin="round"/>
        </svg>
        """
    )


def source_badge_icon_svg(source_type: str = "") -> str:
    """Small icon beside result breadcrumb and RAG source rows."""
    if source_type == "community_qa":
        return _one_line(
            """
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#0B63F6" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M21 14a2 2 0 0 1-2 2H8l-4 4V5a2 2 0 0 1 2-2h13a2 2 0 0 1 2 2z"/>
              <path d="M9.5 9h5M9.5 12h3"/>
            </svg>
            """
        )
    if source_type == "research_repository":
        return _one_line(
            """
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#2563EB" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M14 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7z"/>
              <path d="M14 2v5h5"/>
              <path d="M9 13h6M9 17h4"/>
            </svg>
            """
        )
    return _one_line(
        """
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#3B82F6" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M14 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7z"/>
          <path d="M14 2v5h5"/>
          <path d="M9 12h6M9 16h6"/>
        </svg>
        """
    )


def home_corner_waves_html() -> str:
    """Subtle bottom-left and bottom-right light-blue wave backdrops matching the reference mockup."""
    return _one_line(
        """
        <div class="qx-wave-backdrop" aria-hidden="true">
          <svg class="qx-wave-left" viewBox="0 0 500 280" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M0 70C95 95 160 175 280 215C375 246 445 255 500 280H0V70Z" fill="#EFF5FF" fill-opacity="0.88"/>
            <path d="M0 140C105 160 185 215 315 245C395 264 455 270 500 280H0V140Z" fill="#E3EEFF" fill-opacity="0.68"/>
          </svg>
          <svg class="qx-wave-right" viewBox="0 0 520 300" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M520 40C410 75 335 165 210 215C115 253 50 272 0 300H520V40Z" fill="#EFF5FF" fill-opacity="0.9"/>
            <path d="M520 120C425 145 350 205 235 245C145 276 75 286 0 300H520V120Z" fill="#E3EEFF" fill-opacity="0.68"/>
          </svg>
        </div>
        """
    )
