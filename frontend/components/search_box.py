"""Real-time as-you-type Auto-Suggest SearchBox component using Streamlit v2 bidirectional component."""

import streamlit as st
import streamlit.components.v2 as st_v2

_SEARCH_BOX_HTML = '<div id="qx-root"></div>'

_SEARCH_BOX_CSS = """
:host {
  display: block;
  width: 100%;
  position: relative;
  z-index: 50;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}
* {
  box-sizing: border-box;
}
.qx-wrap {
  position: relative;
  width: 100%;
  margin: 0 auto;
}
.qx-wrap.is-home {
  max-width: 650px;
}
.qx-wrap.is-header {
  max-width: 640px;
}
.qx-pill-anchor {
  position: relative;
  width: 100%;
}
.qx-pill {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #FFFFFF;
  border: 1px solid #DCE3EC;
  border-radius: 9999px;
  padding: 0 14px;
  height: 48px;
  box-shadow: 0 3px 14px rgba(15, 23, 42, 0.06);
  transition: box-shadow 0.18s ease, border-color 0.18s ease;
}
.is-header .qx-pill {
  height: 44px;
  padding: 0 10px 0 14px;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
}
.qx-pill:hover,
.qx-pill:focus-within {
  border-color: #CBD5E1;
  box-shadow: 0 5px 20px rgba(15, 23, 42, 0.09);
}
.qx-left-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.qx-input {
  flex: 1;
  min-width: 0;
  border: none;
  outline: none;
  background: transparent;
  font-size: 15px;
  color: #111827;
  font-family: inherit;
  height: 100%;
}
.qx-input::placeholder {
  color: #6B7280;
}
.qx-icon-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: none;
  background: transparent;
  border-radius: 999px;
  width: 32px;
  height: 32px;
  padding: 0;
  cursor: pointer;
  color: #6B7280;
  flex-shrink: 0;
  transition: background-color 0.15s ease, color 0.15s ease;
}
.qx-icon-btn:hover {
  background: #F3F4F6;
  color: #111827;
}
.qx-submit-icon-btn {
  color: #0B63F6;
}
.qx-submit-icon-btn:hover {
  background: #EFF6FF;
  color: #0852D1;
}
.qx-clear-btn {
  display: none;
}
.qx-clear-btn.is-visible {
  display: inline-flex;
}
.qx-bar-icons {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.qx-dropdown {
  display: none;
  position: absolute;
  top: calc(100% + 6px);
  left: 0;
  right: 0;
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 16px;
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.12);
  padding: 6px;
  z-index: 9999;
}
.qx-dropdown.is-open {
  display: block;
}
.qx-dropdown-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 10px 6px;
  font-size: 11px;
  font-weight: 600;
  color: #6B7280;
  letter-spacing: 0.02em;
}
.qx-sugg-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  border-radius: 10px;
  padding: 7px 10px;
  cursor: pointer;
  transition: background-color 0.12s ease;
}
.qx-sugg-row:hover,
.qx-sugg-row.is-active {
  background: #EFF6FF;
}
.qx-sugg-main {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex: 1;
}
.qx-sugg-text {
  font-size: 14px;
  color: #374151;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.qx-sugg-text strong {
  color: #111827;
  font-weight: 600;
}
.qx-sugg-fill {
  border: none;
  background: transparent;
  color: #9CA3AF;
  border-radius: 6px;
  width: 24px;
  height: 24px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 13px;
  flex-shrink: 0;
}
.qx-sugg-fill:hover {
  background: #DBEAFE;
  color: #0B63F6;
}
.qx-cta-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  margin-top: 20px;
  flex-wrap: wrap;
}
.qx-cta-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 44px;
  min-width: 148px;
  padding: 0 22px;
  border-radius: 9999px;
  font-family: inherit;
  font-size: 14.5px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.16s ease;
  white-space: nowrap;
}
.qx-cta-primary {
  background: #0B63F6;
  color: #FFFFFF;
  border: 1px solid #0B63F6;
  box-shadow: 0 4px 12px rgba(11, 99, 246, 0.24);
}
.qx-cta-primary:hover {
  background: #0852D1;
  border-color: #0852D1;
  transform: translateY(-1px);
}
.qx-cta-secondary {
  background: #F4F7FC;
  color: #1F2937;
  border: 1px solid #E2E8F0;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
}
.qx-cta-secondary:hover {
  background: #EAF1FC;
  border-color: #CBD5E1;
  color: #111827;
}
"""

_SEARCH_BOX_JS = r"""
const SEARCH_SVG = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0B63F6" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7.5"/><path d="M20.5 20.5L16.4 16.4"/></svg>`;
const SUGG_SVG = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#9CA3AF" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7.5"/><path d="M20.5 20.5L16.4 16.4"/></svg>`;
const CLOSE_SVG = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6L6 18M6 6l12 12"/></svg>`;
const MIC_SVG = `<svg width="17" height="17" viewBox="0 0 24 24" fill="none"><rect x="9" y="2.5" width="6" height="11" rx="3" fill="#4285F4"/><path d="M5.5 11.5C5.5 15.09 8.41 18 12 18C15.59 18 18.5 15.09 18.5 11.5" stroke="#FBBC05" stroke-width="2.1" stroke-linecap="round"/><path d="M12 18C14.7 18 17.02 16.35 18 14" stroke="#EA4335" stroke-width="2.1" stroke-linecap="round"/><path d="M12 18V21.5" stroke="#34A853" stroke-width="2.2" stroke-linecap="round"/></svg>`;
const LENS_SVG = `<svg width="17" height="17" viewBox="0 0 24 24" fill="none"><path d="M7 4H9.5M4 9.5V7C4 5.34 5.34 4 7 4" stroke="#EA4335" stroke-width="2.1" stroke-linecap="round"/><path d="M14.5 4H17C18.66 4 20 5.34 20 7V9.5" stroke="#FBBC05" stroke-width="2.1" stroke-linecap="round"/><path d="M20 14.5V17C20 18.66 18.66 20 17 20H14.5" stroke="#4285F4" stroke-width="2.1" stroke-linecap="round"/><path d="M9.5 20H7C5.34 20 4 18.66 4 17V14.5" stroke="#34A853" stroke-width="2.1" stroke-linecap="round"/><circle cx="12" cy="12" r="3" fill="#4285F4"/><circle cx="17.2" cy="17.2" r="1.3" fill="#34A853"/></svg>`;
const WHITE_SEARCH_SVG = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7.5"/><path d="M20.5 20.5L16.4 16.4"/></svg>`;
const SPARKLE_SVG = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M12 2.5L14.2 9.2L21 11.5L14.2 13.8L12 20.5L9.8 13.8L3 11.5L9.8 9.2L12 2.5Z" stroke="#0B63F6" stroke-width="1.9" stroke-linejoin="round" fill="#E8F1FE"/><circle cx="18.5" cy="5.5" r="1.2" fill="#0B63F6"/></svg>`;

function escapeHtml(text) {
  return String(text || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function normalizeArabic(text) {
  return String(text || "")
    .replace(/[\u064B-\u065F\u0670]/g, "")
    .replace(/[أإآ]/g, "ا")
    .replace(/ى/g, "ي")
    .replace(/ة/g, "ه")
    .trim();
}

function isArabicText(text) {
  return /[\u0600-\u06FF]/.test(String(text || ""));
}

function getWordSuggestions(rawQuery, vocab, limit = 7) {
  const trimmedLeft = rawQuery.replace(/^\s+/, "");
  if (!trimmedLeft) {
    return [];
  }

  if (isArabicText(trimmedLeft)) {
    const queryNorm = normalizeArabic(trimmedLeft);
    if (!queryNorm) return [];
    const strippedQ = queryNorm.startsWith("ال") ? queryNorm.slice(2) : queryNorm;
    const results = [];

    for (let i = 0; i < vocab.length; i++) {
      const term = vocab[i];
      if (!isArabicText(term)) continue;
      const candNorm = normalizeArabic(term);
      const strippedC = candNorm.startsWith("ال") ? candNorm.slice(2) : candNorm;
      const wordMatch = candNorm.split(/\s+/).some((w) => w.startsWith(queryNorm));
      if (candNorm.startsWith(queryNorm) || (strippedQ && strippedC.startsWith(strippedQ)) || wordMatch) {
        const matchPos = candNorm.startsWith(queryNorm) ? queryNorm.length : 0;
        results.push({
          full: term,
          prefix: "",
          typed: term.slice(0, matchPos),
          rest: term.slice(matchPos),
        });
        if (results.length >= limit) break;
      }
    }
    return results;
  }

  if (/\s$/.test(rawQuery)) {
    return [];
  }
  const tokens = trimmedLeft.split(/\s+/);
  const last = (tokens[tokens.length - 1] || "").toLowerCase();
  if (!last) return [];
  const prefix = tokens.slice(0, -1).join(" ");

  const results = [];
  for (let i = 0; i < vocab.length; i++) {
    const word = vocab[i];
    if (isArabicText(word)) continue;
    if (word.startsWith(last)) {
      results.push({
        full: prefix ? `${prefix} ${word}` : word,
        prefix,
        typed: last,
        rest: word.slice(last.length),
      });
      if (results.length >= limit) break;
    }
  }
  return results;
}

export default function(component) {
  const { data, parentElement, setTriggerValue } = component;
  const root = parentElement.querySelector("#qx-root");
  if (!root) return;

  const cfg = data || {};
  const mode = cfg.mode === "header" ? "header" : "home";
  const vocab = Array.isArray(cfg.vocab) ? cfg.vocab : [];
  const initialQuery = typeof cfg.initialQuery === "string" ? cfg.initialQuery : "";
  const placeholder = cfg.placeholder || "Search for documents, topics, or ask a question...";

  root._vocab = vocab;
  root._mode = mode;

  if (!root._initialized) {
    root._initialized = true;
    root._activeIndex = -1;
    root._suggestions = [];
    root._lastSyncedInitial = initialQuery;

    root.innerHTML = `
      <div class="qx-wrap ${mode === "header" ? "is-header" : "is-home"}">
        <div class="qx-pill-anchor">
          <div class="qx-pill">
            <span class="qx-left-icon">${SEARCH_SVG}</span>
            <input class="qx-input" type="text" dir="auto" autocomplete="off" spellcheck="false" placeholder="${escapeHtml(placeholder)}" />
            <button type="button" class="qx-icon-btn qx-clear-btn" title="Clear query" aria-label="Clear">${CLOSE_SVG}</button>
            <div class="qx-bar-icons">${MIC_SVG}${LENS_SVG}</div>
            ${mode === "header" ? `<button type="button" class="qx-icon-btn qx-submit-icon-btn" title="Run search" aria-label="Search">${SEARCH_SVG}</button>` : ""}
          </div>
          <div class="qx-dropdown" role="listbox"></div>
        </div>
        ${
          mode === "home"
            ? `<div class="qx-cta-row">
                 <button type="button" class="qx-cta-btn qx-cta-primary" data-action="search">${WHITE_SEARCH_SVG}<span>Search</span></button>
                 <button type="button" class="qx-cta-btn qx-cta-secondary" data-action="rag">${SPARKLE_SVG}<span>Ask with RAG</span></button>
               </div>`
            : ""
        }
      </div>
    `;

    const input = root.querySelector(".qx-input");
    const clearBtn = root.querySelector(".qx-clear-btn");
    const dropdown = root.querySelector(".qx-dropdown");
    const headerSubmitBtn = root.querySelector(".qx-submit-icon-btn");
    const ctaBtns = root.querySelectorAll(".qx-cta-btn");

    input.value = initialQuery;

    const syncClearBtn = () => {
      if (input.value.length > 0) {
        clearBtn.classList.add("is-visible");
      } else {
        clearBtn.classList.remove("is-visible");
      }
    };

    const closeDropdown = () => {
      dropdown.classList.remove("is-open");
      root._activeIndex = -1;
    };

    const renderDropdown = () => {
      const suggestions = getWordSuggestions(input.value, root._vocab || [], 7);
      root._suggestions = suggestions;
      if (!suggestions.length) {
        closeDropdown();
        return;
      }

      const rowsHtml = suggestions
        .map((item, idx) => {
          const activeCls = idx === root._activeIndex ? " is-active" : "";
          const prefixPart = item.prefix ? `${escapeHtml(item.prefix)} ` : "";
          return `
            <div class="qx-sugg-row${activeCls}" data-index="${idx}" role="option">
              <div class="qx-sugg-main">
                ${SUGG_SVG}
                <span class="qx-sugg-text" dir="auto">${prefixPart}${escapeHtml(item.typed)}<strong>${escapeHtml(item.rest)}</strong></span>
              </div>
              <button type="button" class="qx-sugg-fill" data-fill-index="${idx}" title="Fill into search bar">↖</button>
            </div>
          `;
        })
        .join("");

      dropdown.innerHTML = `
        <div class="qx-dropdown-header">
          <span>Auto-Suggest</span>
          <span>${suggestions.length} terms</span>
        </div>
        ${rowsHtml}
      `;
      dropdown.classList.add("is-open");

      dropdown.querySelectorAll(".qx-sugg-row").forEach((row) => {
        row.addEventListener("mousedown", (e) => {
          e.preventDefault();
          const fillBtn = e.target.closest("[data-fill-index]");
          if (fillBtn) {
            const idx = Number(fillBtn.getAttribute("data-fill-index"));
            const chosen = root._suggestions[idx];
            if (chosen) {
              input.value = chosen.full + " ";
              syncClearBtn();
              renderDropdown();
              input.focus();
            }
            return;
          }
          const idx = Number(row.getAttribute("data-index"));
          const chosen = root._suggestions[idx];
          if (chosen) {
            input.value = chosen.full;
            syncClearBtn();
            closeDropdown();
            setTriggerValue("submit", { query: chosen.full, action: "search", ts: Date.now() });
          }
        });
      });
    };

    const triggerAction = (action) => {
      closeDropdown();
      const val = input.value;
      setTriggerValue("submit", { query: val, action, ts: Date.now() });
    };

    input.addEventListener("input", () => {
      root._activeIndex = -1;
      syncClearBtn();
      renderDropdown();
    });

    input.addEventListener("focus", () => {
      if (input.value.trim()) {
        renderDropdown();
      }
    });

    input.addEventListener("blur", () => {
      setTimeout(() => closeDropdown(), 140);
    });

    input.addEventListener("keydown", (e) => {
      const suggestions = root._suggestions || [];
      if (e.key === "ArrowDown" && suggestions.length) {
        e.preventDefault();
        root._activeIndex = (root._activeIndex + 1) % suggestions.length;
        renderDropdown();
        return;
      }
      if (e.key === "ArrowUp" && suggestions.length) {
        e.preventDefault();
        root._activeIndex = (root._activeIndex - 1 + suggestions.length) % suggestions.length;
        renderDropdown();
        return;
      }
      if (e.key === "Tab" && suggestions.length && dropdown.classList.contains("is-open")) {
        e.preventDefault();
        const pick = suggestions[root._activeIndex >= 0 ? root._activeIndex : 0];
        if (pick) {
          input.value = pick.full + " ";
          syncClearBtn();
          renderDropdown();
        }
        return;
      }
      if (e.key === "Escape") {
        closeDropdown();
        return;
      }
      if (e.key === "Enter") {
        e.preventDefault();
        if (root._activeIndex >= 0 && suggestions[root._activeIndex]) {
          input.value = suggestions[root._activeIndex].full;
          syncClearBtn();
        }
        triggerAction("search");
      }
    });

    clearBtn.addEventListener("click", () => {
      input.value = "";
      syncClearBtn();
      closeDropdown();
      if (root._mode === "header") {
        setTriggerValue("cleared", { ts: Date.now() });
      }
      input.focus();
    });

    if (headerSubmitBtn) {
      headerSubmitBtn.addEventListener("click", () => triggerAction("search"));
    }

    ctaBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const action = btn.getAttribute("data-action") || "search";
        triggerAction(action);
      });
    });

    syncClearBtn();
  } else {
    const input = root.querySelector(".qx-input");
    const clearBtn = root.querySelector(".qx-clear-btn");
    if (input && initialQuery !== root._lastSyncedInitial) {
      root._lastSyncedInitial = initialQuery;
      input.value = initialQuery;
      if (clearBtn) {
        if (initialQuery.length > 0) clearBtn.classList.add("is-visible");
        else clearBtn.classList.remove("is-visible");
      }
    }
  }
}
"""

_QUERYX_SEARCH_BOX = st_v2.component(
    "queryx_search_box",
    html=_SEARCH_BOX_HTML,
    css=_SEARCH_BOX_CSS,
    js=_SEARCH_BOX_JS,
    isolate_styles=True,
)


def render_search_box(
    *,
    key: str,
    mode: str,
    vocab: list[str],
    initial_query: str = "",
    placeholder: str = "Search for documents, topics, or ask a question...",
):
    """Mount the live Auto-Suggest SearchBox and return its ComponentResult."""
    return _QUERYX_SEARCH_BOX(
        key=key,
        data={
            "mode": mode,
            "vocab": vocab,
            "initialQuery": initial_query,
            "placeholder": placeholder,
        },
        on_submit_change=lambda: None,
        on_cleared_change=lambda: None,
    )
