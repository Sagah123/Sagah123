#!/usr/bin/env python3
"""Generate static Win95 Neon Cyan CRT profile SVGs for Sagah123.

Stdlib Python only (zero external dependencies). Edit the structured data
sections below to add future PRs, projects, or tools, then run:

    python3 .github/scripts/render_profile_svgs.py

Generates:
- assets/terminal.svg
- assets/btn_prs.svg
- assets/tools_grid.svg
- assets/card_stlib_protections.svg
- assets/card_stlib_packets.svg
- assets/card_merged_work.svg
- assets/card_projects.svg

Does NOT touch dynamic stat SVGs (wakatime_clock.svg, commit_signal.svg),
which remain managed by .github/scripts/update_stats.py.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "assets"

FONT_STACK = (
    "ui-monospace, 'Cascadia Mono', Consolas, 'Liberation Mono', Menlo, monospace"
)

# Palette (Win95 Neon Cyan CRT)
BG_OUTER = "#121320"
BG_INSET = "#080a10"
BG_BTN = "#1a1c2e"
BEVEL_LIGHT = "#273047"
BEVEL_BTN_LIGHT = "#334155"
BEVEL_DARK = "#06070c"
INSET_DARK = "#040508"
BORDER_SUBTLE = "#1e293b"

CYAN = "#00f0ff"
CYAN_LIGHT = "#8ef9ff"
CYAN_MID = "#00b4d8"
YELLOW = "#fcee0a"
MAGENTA = "#ff2a6d"
GREEN = "#10b981"

TEXT_BRIGHT = "#e2e8f0"
TEXT_SOFT = "#cbd5e1"
TEXT_MUTED = "#94a3b8"
TEXT_DIM = "#64748b"

SCANLINE_DEFS = """  <defs>
    <linearGradient id="tb" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#1a233a"/>
      <stop offset="100%" stop-color="#0b0e18"/>
    </linearGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="none"/>
      <rect y="2" width="4" height="2" fill="#000000" fill-opacity="0.18"/>
    </pattern>
  </defs>"""


# ---------------------------------------------------------------------------
# Editable Profile Data (update here when adding new PRs / projects / tools)
# ---------------------------------------------------------------------------

TERMINAL_CONFIG = {
    "title": "bash \u2014 sagah123",
    "tty": "tty1",
    "user": "sagah123",
    "host": "fedora",
    "header_tag": "SYS // EMBEDDED",
    "rows": [
        {
            "key": "role",
            "value": "Firmware & Systems @ Hyperloop UPV",
            "highlight": "Hyperloop UPV",
            "highlight_color": CYAN,
            "color": TEXT_BRIGHT,
        },
        {
            "key": "focus",
            "value": "C++20/23, bare-metal STM32, LwIP TCP/UDP",
            "color": TEXT_BRIGHT,
        },
        {
            "key": "stack",
            "value": "Zero-copy protocols, Odin, Python, Linux",
            "color": TEXT_BRIGHT,
        },
        {
            "key": "loc/os",
            "value": "Valencia, ES (EN/ES/RU) \u00b7 Fedora / Windows",
            "color": TEXT_SOFT,
        },
    ],
    "prompt_dir": "~/hyper",
    "prompt_cmd": "git log --author=Sagah123 --stat",
}

BTN_PRS_CONFIG = {
    "filename": "btn_prs.svg",
    "width": 176,
    "height": 40,
    "label": "ST-LIB PRs",
    "icon": "pr_merge",
    "icon_x": 33,
    "text_x": 59,
    "crisp_edges": True,
}

BTN_TELEGRAM_CONFIG = {
    "filename": "btn_telegram.svg",
    "width": 218,
    "height": 40,
    "label": "TELEGRAM // @sagah84",
    "icon": "telegram",
    "icon_x": 14,
    "text_x": 38,
    "crisp_edges": False,
}

BTN_LINKEDIN_CONFIG = {
    "filename": "btn_linkedin.svg",
    "width": 140,
    "height": 40,
    "label": "LINKEDIN",
    "icon": "linkedin",
    "icon_x": 22,
    "text_x": 48,
    "crisp_edges": True,
}

# 12 tools -> 4 rows x 3 columns (888x286)
TOOLS_CONFIG: list[dict[str, str]] = [
    {"label": "C++20 / 23", "icon": "cpp"},
    {"label": "C", "icon": "c"},
    {"label": "Python", "icon": "python"},
    {"label": "Odin", "icon": "odin"},
    {"label": "STM32", "icon": "stm32"},
    {"label": "LwIP / TCP-UDP", "icon": "lwip"},
    {"label": "CMake", "icon": "cmake"},
    {"label": "GCC / GDB", "icon": "gcc"},
    {"label": "Git", "icon": "git"},
    {"label": "VS Code", "icon": "vscode"},
    {"label": "Linux (Fedora)", "icon": "fedora"},
    {"label": "Bash / Shell", "icon": "shell"},
]


@dataclass(frozen=True)
class ShowcaseCard:
    filename: str
    title: str
    badge_text: str
    badge_color: str
    badge_bg: str
    badge_border: str
    led_color: str
    tag_text: str
    tag_color: str
    tag_bg: str
    repo_label: str
    lines: tuple[str, ...]
    status_text: str
    status_color: str
    cta_text: str
    accent_color: str


SHOWCASE_CARDS: list[ShowcaseCard] = [
    ShowcaseCard(
        filename="card_stlib_protections.svg",
        title="ST-LIB // ADJv3 PROTECTIONS",
        badge_text="#694 \u00b7 #701",
        badge_color=YELLOW,
        badge_bg="#181608",
        badge_border=CYAN,
        led_color=CYAN,
        tag_text="C++23 \u00b7 LwIP \u00b7 STM32",
        tag_color=CYAN,
        tag_bg="#0b1f2a",
        repo_label="Hyperloop-UPV/ST-LIB",
        lines=(
            "> Bit-packed 13b/3b protection wire protocol",
            "> Raw LwIP tcp_pcb PacketTransport + RTC sync",
            "> Split urgent/normal fault queues (PR #701)",
            "> Host simulator unit tests (+847/-353)",
        ),
        status_text="OPEN \u00b7 READY FOR CODEGEN",
        status_color=YELLOW,
        cta_text="CLICK TO VIEW PR ->",
        accent_color=CYAN,
    ),
    ShowcaseCard(
        filename="card_stlib_packets.svg",
        title="ST-LIB // PACKETS & ORDERS",
        badge_text="#697",
        badge_color=CYAN,
        badge_bg="#0b1f2a",
        badge_border=CYAN,
        led_color=CYAN,
        tag_text="ZERO-COPY \u00b7 ZERO-HEAP",
        tag_color=YELLOW,
        tag_bg="#1d1a08",
        repo_label="Hyperloop-UPV/ST-LIB",
        lines=(
            "> Rewrote Packet/Order with composition",
            "> Removed vtables, new[] & std::map (44 files)",
            "> extern link-time tables + UB-safe memcpy",
            "> LwIP TCP/UDP framing + 162L ABI spec (+1295/-1345)",
        ),
        status_text="OPEN \u00b7 39 COMMITS",
        status_color=CYAN,
        cta_text="CLICK TO VIEW PR ->",
        accent_color=CYAN,
    ),
    ShowcaseCard(
        filename="card_merged_work.svg",
        title="MERGED // CLI & HARDWARE",
        badge_text="MERGED",
        badge_color=GREEN,
        badge_bg="#082018",
        badge_border=GREEN,
        led_color=GREEN,
        tag_text="ODIN \u00b7 STM32H7",
        tag_color=GREEN,
        tag_bg="#082018",
        repo_label="Hyperloop-UPV",
        lines=(
            "> Hyper-fw-cli #1 (Odin v0.3.0): hyper clean",
            "  arena temp_allocator + git sparse-checkout",
            "> ST-LIB #689 (STM32H7): TIMx->CCRx PWM fix",
            "  compile-time if constexpr channel reader",
        ),
        status_text="UPSTREAM MERGED",
        status_color=GREEN,
        cta_text="CLICK TO VIEW PR ->",
        accent_color=GREEN,
    ),
    ShowcaseCard(
        filename="card_projects.svg",
        title="PROJECTS // PERSONAL REPOS",
        badge_text="C++20 \u00b7 OSS",
        badge_color=TEXT_BRIGHT,
        badge_bg="#210d17",
        badge_border=MAGENTA,
        led_color=MAGENTA,
        tag_text="OPEN SOURCE",
        tag_color=MAGENTA,
        tag_bg="#210d17",
        repo_label="github.com/Sagah123",
        lines=(
            "> Chip-8-emulator: C++20 / SDL3 / CMake VM",
            "  35+ opcodes, 500 Hz CPU + 60 Hz timers",
            "> dota2-auto-accept: Win32 API utility (C++)",
        ),
        status_text="ACTIVE REPOS",
        status_color=TEXT_MUTED,
        cta_text="ALL REPOS ->",
        accent_color=MAGENTA,
    ),
]


# ---------------------------------------------------------------------------
# 16x16 Crisp Pixel-Art Icon Library (all coords in 0..15)
# ---------------------------------------------------------------------------

PIXEL_ICONS: dict[str, str] = {
    # Reused from original tools_grid.svg
    "cpp": """      <rect x="2" y="3" width="5" height="2" fill="#00f0ff"/>
      <rect x="1" y="4" width="2" height="8" fill="#00f0ff"/>
      <rect x="2" y="11" width="5" height="2" fill="#00f0ff"/>
      <rect x="6" y="4" width="1" height="2" fill="#00f0ff"/>
      <rect x="6" y="10" width="1" height="2" fill="#00f0ff"/>
      <rect x="9" y="6" width="1" height="4" fill="#ff2a6d"/>
      <rect x="8" y="7" width="3" height="2" fill="#ff2a6d"/>
      <rect x="13" y="6" width="1" height="4" fill="#ff2a6d"/>
      <rect x="12" y="7" width="3" height="2" fill="#ff2a6d"/>""",
    "c": """      <rect x="5" y="3" width="6" height="2" fill="#00f0ff"/>
      <rect x="4" y="4" width="2" height="8" fill="#00f0ff"/>
      <rect x="5" y="11" width="6" height="2" fill="#00f0ff"/>
      <rect x="10" y="4" width="2" height="2" fill="#00f0ff"/>
      <rect x="10" y="10" width="2" height="2" fill="#00f0ff"/>""",
    "python": """      <rect x="4" y="2" width="6" height="5" fill="#00f0ff"/>
      <rect x="5" y="3" width="1" height="1" fill="#080a10"/>
      <rect x="2" y="5" width="4" height="5" fill="#00f0ff"/>
      <rect x="6" y="9" width="6" height="5" fill="#fcee0a"/>
      <rect x="10" y="12" width="1" height="1" fill="#080a10"/>
      <rect x="10" y="6" width="4" height="5" fill="#fcee0a"/>""",
    "stm32": """      <rect x="5" y="1" width="1" height="2" fill="#fcee0a"/>
      <rect x="8" y="1" width="1" height="2" fill="#fcee0a"/>
      <rect x="10" y="1" width="1" height="2" fill="#fcee0a"/>
      <rect x="5" y="13" width="1" height="2" fill="#fcee0a"/>
      <rect x="8" y="13" width="1" height="2" fill="#fcee0a"/>
      <rect x="10" y="13" width="1" height="2" fill="#fcee0a"/>
      <rect x="1" y="5" width="2" height="1" fill="#fcee0a"/>
      <rect x="1" y="8" width="2" height="1" fill="#fcee0a"/>
      <rect x="1" y="10" width="2" height="1" fill="#fcee0a"/>
      <rect x="13" y="5" width="2" height="1" fill="#fcee0a"/>
      <rect x="13" y="8" width="2" height="1" fill="#fcee0a"/>
      <rect x="13" y="10" width="2" height="1" fill="#fcee0a"/>
      <rect x="3" y="3" width="10" height="10" fill="#1e293b"/>
      <rect x="4" y="4" width="8" height="8" fill="#080a10"/>
      <rect x="5" y="5" width="1" height="1" fill="#ff2a6d"/>
      <rect x="6" y="7" width="4" height="3" fill="#00f0ff"/>
      <rect x="7" y="8" width="2" height="1" fill="#080a10"/>""",
    "cmake": """      <rect x="7" y="2" width="2" height="4" fill="#ff2a6d"/>
      <rect x="5" y="6" width="6" height="3" fill="#00f0ff"/>
      <rect x="3" y="9" width="4" height="4" fill="#00f0ff"/>
      <rect x="9" y="9" width="4" height="4" fill="#fcee0a"/>
      <rect x="5" y="12" width="6" height="2" fill="#ff2a6d"/>""",
    "gcc": """      <rect x="7" y="1" width="2" height="2" fill="#fcee0a"/>
      <rect x="7" y="13" width="2" height="2" fill="#fcee0a"/>
      <rect x="1" y="7" width="2" height="2" fill="#fcee0a"/>
      <rect x="13" y="7" width="2" height="2" fill="#fcee0a"/>
      <rect x="3" y="3" width="2" height="2" fill="#fcee0a"/>
      <rect x="11" y="3" width="2" height="2" fill="#fcee0a"/>
      <rect x="3" y="11" width="2" height="2" fill="#fcee0a"/>
      <rect x="11" y="11" width="2" height="2" fill="#fcee0a"/>
      <rect x="4" y="3" width="8" height="10" fill="#fcee0a"/>
      <rect x="3" y="4" width="10" height="8" fill="#fcee0a"/>
      <rect x="5" y="5" width="6" height="6" fill="#080a10"/>
      <rect x="7" y="6" width="2" height="4" fill="#00f0ff"/>
      <rect x="6" y="7" width="4" height="2" fill="#00f0ff"/>
      <rect x="7" y="7" width="2" height="2" fill="#ff2a6d"/>""",
    "git": """      <rect x="4" y="3" width="2" height="10" fill="#ff2a6d"/>
      <rect x="3" y="3" width="4" height="2" fill="#ff2a6d"/>
      <rect x="3" y="11" width="4" height="2" fill="#ff2a6d"/>
      <rect x="6" y="7" width="4" height="2" fill="#00f0ff"/>
      <rect x="10" y="5" width="3" height="4" fill="#00f0ff"/>""",
    # Custom matching 16x16 pixel-art icons
    "odin": """      <rect x="5" y="1" width="6" height="2" fill="#00f0ff"/>
      <rect x="3" y="2" width="10" height="2" fill="#00f0ff"/>
      <rect x="2" y="3" width="12" height="10" fill="#00b4d8"/>
      <rect x="1" y="5" width="14" height="6" fill="#00f0ff"/>
      <rect x="3" y="12" width="10" height="2" fill="#00b4d8"/>
      <rect x="5" y="13" width="6" height="2" fill="#00b4d8"/>
      <rect x="5" y="2" width="5" height="1" fill="#8ef9ff"/>
      <rect x="4" y="4" width="8" height="8" fill="#080a10"/>
      <rect x="7" y="4" width="2" height="8" fill="#fcee0a"/>
      <rect x="6" y="6" width="4" height="2" fill="#fcee0a"/>
      <rect x="7" y="5" width="2" height="1" fill="#ff2a6d"/>""",
    "lwip": """      <rect x="2" y="3" width="9" height="2" fill="#00f0ff"/>
      <rect x="10" y="1" width="2" height="6" fill="#00f0ff"/>
      <rect x="12" y="2" width="2" height="4" fill="#8ef9ff"/>
      <rect x="14" y="3" width="1" height="2" fill="#8ef9ff"/>
      <rect x="4" y="7" width="2" height="2" fill="#ff2a6d"/>
      <rect x="7" y="7" width="2" height="2" fill="#00f0ff"/>
      <rect x="10" y="7" width="2" height="2" fill="#10b981"/>
      <rect x="5" y="11" width="9" height="2" fill="#fcee0a"/>
      <rect x="4" y="9" width="2" height="6" fill="#fcee0a"/>
      <rect x="2" y="10" width="2" height="4" fill="#fcee0a"/>
      <rect x="1" y="11" width="1" height="2" fill="#fcee0a"/>""",
    "vscode": """      <rect x="11" y="1" width="2" height="14" fill="#8ef9ff"/>
      <rect x="12" y="2" width="2" height="12" fill="#00f0ff"/>
      <rect x="9" y="2" width="2" height="2" fill="#00f0ff"/>
      <rect x="7" y="4" width="2" height="2" fill="#00f0ff"/>
      <rect x="5" y="6" width="2" height="4" fill="#00f0ff"/>
      <rect x="7" y="10" width="2" height="2" fill="#00f0ff"/>
      <rect x="9" y="12" width="2" height="2" fill="#00f0ff"/>
      <rect x="3" y="4" width="2" height="2" fill="#00b4d8"/>
      <rect x="2" y="5" width="2" height="1" fill="#00b4d8"/>
      <rect x="3" y="10" width="2" height="2" fill="#00b4d8"/>
      <rect x="2" y="10" width="2" height="1" fill="#00b4d8"/>
      <rect x="4" y="7" width="2" height="2" fill="#ff2a6d"/>""",
    "shell": """      <rect x="1" y="2" width="14" height="12" fill="#273047"/>
      <rect x="2" y="3" width="12" height="10" fill="#080a10"/>
      <rect x="3" y="5" width="2" height="1" fill="#00f0ff"/>
      <rect x="4" y="6" width="2" height="1" fill="#00f0ff"/>
      <rect x="5" y="7" width="2" height="2" fill="#00f0ff"/>
      <rect x="4" y="9" width="2" height="1" fill="#00f0ff"/>
      <rect x="3" y="10" width="2" height="1" fill="#00f0ff"/>
      <rect x="8" y="10" width="5" height="2" fill="#fcee0a"/>""",
    "fedora": """      <rect x="4" y="1" width="9" height="1" fill="#00f0ff"/>
      <rect x="2" y="2" width="12" height="2" fill="#00f0ff"/>
      <rect x="1" y="4" width="14" height="8" fill="#00f0ff"/>
      <rect x="1" y="12" width="13" height="2" fill="#00b4d8"/>
      <rect x="2" y="14" width="10" height="1" fill="#00b4d8"/>
      <rect x="3" y="3" width="10" height="10" fill="#080a10"/>
      <rect x="8" y="4" width="4" height="2" fill="#e2e8f0"/>
      <rect x="11" y="5" width="1" height="2" fill="#e2e8f0"/>
      <rect x="7" y="5" width="2" height="6" fill="#e2e8f0"/>
      <rect x="5" y="7" width="5" height="2" fill="#8ef9ff"/>
      <rect x="4" y="9" width="4" height="2" fill="#e2e8f0"/>
      <rect x="4" y="10" width="2" height="2" fill="#e2e8f0"/>
      <rect x="5" y="11" width="3" height="1" fill="#e2e8f0"/>""",
    "pr_merge": """    <rect x="2" y="1" width="4" height="4" fill="#00f0ff"/>
    <rect x="3" y="2" width="2" height="2" fill="#1a1c2e"/>
    <rect x="3" y="5" width="2" height="6" fill="#00f0ff"/>
    <rect x="2" y="11" width="4" height="4" fill="#00f0ff"/>
    <rect x="3" y="12" width="2" height="2" fill="#1a1c2e"/>
    <rect x="10" y="11" width="4" height="4" fill="#00f0ff"/>
    <rect x="11" y="12" width="2" height="2" fill="#1a1c2e"/>
    <rect x="11" y="5" width="2" height="6" fill="#00f0ff"/>
    <rect x="10" y="3" width="2" height="2" fill="#00f0ff"/>
    <rect x="6" y="2" width="5" height="2" fill="#00f0ff"/>
    <rect x="6" y="1" width="1" height="1" fill="#8ef9ff"/>
    <rect x="6" y="4" width="1" height="1" fill="#8ef9ff"/>
    <rect x="7" y="2" width="2" height="1" fill="#8ef9ff"/>""",
    "telegram": """    <polygon points="15,2 1,7.5 5.4,9.4 13.4,4.2" fill="#8ef9ff"/>
    <polygon points="15,2 5.4,9.4 6.6,13.6 8.3,10.8" fill="#0088aa"/>
    <polygon points="15,2 7.2,10.1 12.6,14" fill="#00f0ff"/>
    <polygon points="5.4,9.4 6.6,13.6 7.5,10.2" fill="#00b4d8"/>""",
    "linkedin": """    <rect x="2" y="1" width="12" height="14" fill="#00f0ff"/>
    <rect x="1" y="2" width="14" height="12" fill="#00f0ff"/>
    <rect x="2" y="1" width="12" height="1" fill="#8ef9ff"/>
    <rect x="2" y="14" width="12" height="1" fill="#00b4d8"/>
    <rect x="3" y="3" width="2" height="2" fill="#121320"/>
    <rect x="3" y="6" width="2" height="6" fill="#121320"/>
    <rect x="7" y="6" width="2" height="6" fill="#121320"/>
    <rect x="9" y="6" width="3" height="2" fill="#121320"/>
    <rect x="11" y="7" width="2" height="5" fill="#121320"/>""",
}


# ---------------------------------------------------------------------------
# SVG Renderers
# ---------------------------------------------------------------------------


def _pill_width(text: str, font_size: float = 10.0, pad_x: int = 14) -> int:
    """Compute a crisp integer pill width for monospace bold labels."""
    return int(round(len(text) * font_size * 0.64)) + pad_x


def _tspan_escape(text: str) -> str:
    """XML-escape text and preserve boundary spaces inside SVG <tspan> elements."""
    escaped = xml_escape(text)
    if escaped.startswith(" "):
        escaped = "&#160;" + escaped[1:]
    if escaped.endswith(" "):
        escaped = escaped[:-1] + "&#160;"
    return escaped


def _render_styled_card_text(text: str, base_color: str) -> str:
    """Render monospace card text with subtle syntax coloring for diff stats & tags."""
    # Pattern matches (+847/-353), (+1295/-1345), or [BUILDING]
    token_re = re.compile(r"(\(\+\d+/-\d+\)|\[BUILDING\])")
    parts = token_re.split(text)
    if len(parts) == 1:
        return f'<tspan fill="{base_color}">{_tspan_escape(text)}</tspan>'

    out: list[str] = []
    for part in parts:
        if not part:
            continue
        if part == "[BUILDING]":
            out.append(
                f'<tspan fill="{YELLOW}" font-weight="700">{xml_escape(part)}</tspan>'
            )
        elif part.startswith("(+") and "/-" in part and part.endswith(")"):
            inner = part[1:-1]
            added, removed = inner.split("/", 1)
            out.append(
                f'<tspan fill="{TEXT_DIM}">(</tspan>'
                f'<tspan fill="{GREEN}" font-weight="700">{xml_escape(added)}</tspan>'
                f'<tspan fill="{TEXT_DIM}">/</tspan>'
                f'<tspan fill="{MAGENTA}" font-weight="700">{xml_escape(removed)}</tspan>'
                f'<tspan fill="{TEXT_DIM}">)</tspan>'
            )
        else:
            out.append(f'<tspan fill="{base_color}">{_tspan_escape(part)}</tspan>')
    return "".join(out)


def render_terminal_svg(cfg: dict) -> str:
    """Render assets/terminal.svg (628x408) matching rain_window.gif aspect ratio."""
    w, h = 628, 408
    rows_svg: list[str] = []
    start_y = 142
    step_y = 42

    for idx, row in enumerate(cfg["rows"]):
        y = start_y + idx * step_y
        key = xml_escape(row["key"])
        val = row["value"]
        val_color = row.get("color", TEXT_BRIGHT)
        hl = row.get("highlight")
        if hl and hl in val:
            before, after = val.split(hl, 1)
            hl_color = row.get("highlight_color", CYAN)
            val_markup = (
                f'<tspan fill="{val_color}">{_tspan_escape(before)}</tspan>'
                f'<tspan fill="{hl_color}" font-weight="700">{_tspan_escape(hl)}</tspan>'
                + (
                    f'<tspan fill="{val_color}">{_tspan_escape(after)}</tspan>'
                    if after
                    else ""
                )
            )
        else:
            val_markup = xml_escape(val)

        rows_svg.append(
            f'  <text x="28" y="{y}" fill="{YELLOW}" font-size="15" font-weight="700">{key}</text>\n'
            f'  <text x="92" y="{y}" fill="{TEXT_DIM}" font-size="15">::</text>\n'
            f'  <text x="118" y="{y}" fill="{val_color}" font-size="15">{val_markup}</text>'
        )

    swatches = [CYAN, CYAN_MID, GREEN, YELLOW, MAGENTA, TEXT_SOFT]
    swatch_svg = "\n".join(
        f'  <rect x="{28 + i * 24}" y="298" width="18" height="8" fill="{c}"/>'
        for i, c in enumerate(swatches)
    )

    title = xml_escape(cfg["title"])
    tty = xml_escape(cfg["tty"])
    user = xml_escape(cfg["user"])
    host = xml_escape(cfg["host"])
    header_tag = xml_escape(cfg["header_tag"])
    pdir = xml_escape(cfg["prompt_dir"])
    pcmd = xml_escape(cfg["prompt_cmd"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
{SCANLINE_DEFS}
  <style>
    text {{ font-family: {FONT_STACK}; }}
    .cur {{ animation: blink 1.05s steps(1, end) infinite; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
  </style>

  <!-- Window fill & 2px Win95 bevel -->
  <rect width="{w}" height="{h}" fill="{BG_OUTER}"/>
  <rect x="0" y="0" width="{w}" height="2" fill="{BEVEL_LIGHT}"/>
  <rect x="0" y="0" width="2" height="{h}" fill="{BEVEL_LIGHT}"/>
  <rect x="0" y="{h - 2}" width="{w}" height="2" fill="{BEVEL_DARK}"/>
  <rect x="{w - 2}" y="0" width="2" height="{h}" fill="{BEVEL_DARK}"/>

  <!-- 35px Titlebar matching rain_window.gif -->
  <rect x="2" y="2" width="{w - 4}" height="35" fill="url(#tb)"/>
  <rect x="2" y="37" width="{w - 4}" height="1" fill="{BEVEL_LIGHT}"/>
  <text x="16" y="25" fill="{TEXT_SOFT}" font-size="16" font-weight="700">{title}</text>
  <text x="{w - 16}" y="25" fill="{TEXT_DIM}" font-size="15" text-anchor="end">{tty}</text>

  <!-- Inset terminal panel -->
  <rect x="12" y="48" width="604" height="348" fill="{BG_INSET}"/>
  <rect x="12" y="48" width="604" height="2" fill="{INSET_DARK}"/>
  <rect x="12" y="48" width="2" height="348" fill="{INSET_DARK}"/>
  <rect x="12" y="394" width="604" height="2" fill="{BEVEL_LIGHT}"/>
  <rect x="614" y="48" width="2" height="348" fill="{BEVEL_LIGHT}"/>

  <!-- User@Host header -->
  <text x="28" y="86" font-size="22" font-weight="700"><tspan fill="{CYAN}">{user}</tspan><tspan fill="{TEXT_DIM}">@</tspan><tspan fill="{MAGENTA}">{host}</tspan></text>
  <text x="600" y="86" fill="{TEXT_DIM}" font-size="13" text-anchor="end">{header_tag}</text>
  <line x1="28" y1="104" x2="600" y2="104" stroke="{BEVEL_LIGHT}" stroke-width="1"/>

  <!-- Systems Engineering Dossier -->
{chr(10).join(rows_svg)}

  <!-- CRT Palette Swatches -->
{swatch_svg}

  <!-- Bottom prompt -->
  <line x1="28" y1="336" x2="600" y2="336" stroke="{BORDER_SUBTLE}" stroke-dasharray="5 5"/>
  <text x="28" y="369" font-size="15"><tspan fill="{CYAN}" font-weight="700">{pdir}</tspan><tspan fill="{MAGENTA}" font-weight="700">&#160;$&#160;</tspan><tspan fill="{TEXT_SOFT}">{pcmd}</tspan></text>
  <rect x="586" y="354" width="11" height="19" fill="{CYAN}" class="cur"/>

  <!-- Subtle scanlines -->
  <rect x="14" y="50" width="600" height="344" fill="url(#scan)"/>
</svg>
"""


def render_btn_svg(cfg: dict) -> str:
    """Render a Win95 Neon Cyan CRT action button SVG."""
    w = cfg["width"]
    h = cfg["height"]
    label = xml_escape(cfg["label"])
    icon = PIXEL_ICONS[cfg["icon"]]
    icon_x = cfg["icon_x"]
    text_x = cfg["text_x"]
    shape_attr = ' shape-rendering="crispEdges"' if cfg.get("crisp_edges", True) else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  <style>
    text {{ font-family: {FONT_STACK}; }}
  </style>
  <rect width="{w}" height="{h}" fill="{BG_BTN}"/>
  <rect x="0" y="0" width="{w}" height="2" fill="{BEVEL_BTN_LIGHT}"/>
  <rect x="0" y="0" width="2" height="{h}" fill="{BEVEL_BTN_LIGHT}"/>
  <rect x="0" y="{h - 2}" width="{w}" height="2" fill="{BEVEL_DARK}"/>
  <rect x="{w - 2}" y="0" width="2" height="{h}" fill="{BEVEL_DARK}"/>
  <g transform="translate({icon_x}, 12)"{shape_attr}>
{icon}
  </g>
  <text x="{text_x}" y="25" fill="{TEXT_BRIGHT}" font-size="13" font-weight="700">{label}</text>
</svg>
"""


def render_tools_grid_svg(tools: list[dict[str, str]]) -> str:
    """Render assets/tools_grid.svg (888x286 for 4 rows x 3 cols = 12 items)."""
    cols = 3
    rows = (len(tools) + cols - 1) // cols
    cell_w = 272
    cell_h = 48
    gap_x = 12
    gap_y = 10
    start_x = 24
    start_y = 44

    w = 888
    inset_h = 10 + rows * cell_h + (rows - 1) * gap_y + 10
    h = inset_h + 44  # 4 rows -> 242 + 44 = 286

    cells_svg: list[str] = []
    for idx, tool in enumerate(tools):
        r = idx // cols
        c = idx % cols
        cx = start_x + c * (cell_w + gap_x)
        cy = start_y + r * (cell_h + gap_y)
        icon_markup = PIXEL_ICONS[tool["icon"]]
        label = xml_escape(tool["label"])
        cells_svg.append(
            f'  <rect x="{cx}" y="{cy}" width="{cell_w}" height="{cell_h}" fill="{BG_OUTER}" stroke="{BORDER_SUBTLE}"/>\n'
            f'  <rect x="{cx}" y="{cy}" width="{cell_w}" height="1" fill="{BEVEL_LIGHT}"/>\n'
            f'  <g transform="translate({cx + 14}, {cy + 10}) scale(1.75)" shape-rendering="crispEdges">\n'
            f"{icon_markup}\n"
            f"  </g>\n"
            f'  <text x="{cx + 56}" y="{cy + 29}" fill="{TEXT_BRIGHT}" font-size="14" font-weight="700">{label}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
{SCANLINE_DEFS}
  <style>
    text {{ font-family: {FONT_STACK}; }}
  </style>
  <!-- Window outer fill & 2px Win95 bevel -->
  <rect width="{w}" height="{h}" fill="{BG_OUTER}"/>
  <rect x="0" y="0" width="{w}" height="2" fill="{BEVEL_LIGHT}"/>
  <rect x="0" y="0" width="2" height="{h}" fill="{BEVEL_LIGHT}"/>
  <rect x="0" y="{h - 2}" width="{w}" height="2" fill="{BEVEL_DARK}"/>
  <rect x="{w - 2}" y="0" width="2" height="{h}" fill="{BEVEL_DARK}"/>

  <!-- Titlebar -->
  <rect x="2" y="2" width="{w - 4}" height="26" fill="url(#tb)"/>
  <rect x="2" y="27" width="{w - 4}" height="1" fill="{BEVEL_LIGHT}"/>
  <text x="12" y="19" fill="{TEXT_SOFT}" font-size="12" font-weight="700">TOOLS // ENVIRONMENT</text>
  <text x="{w - 12}" y="19" fill="{TEXT_DIM}" font-size="11" text-anchor="end">{len(tools)} ITEMS</text>

  <!-- Inset panel -->
  <rect x="10" y="34" width="{w - 20}" height="{inset_h}" fill="{BG_INSET}"/>
  <rect x="10" y="34" width="{w - 20}" height="2" fill="{INSET_DARK}"/>
  <rect x="10" y="34" width="2" height="{inset_h}" fill="{INSET_DARK}"/>
  <rect x="10" y="{34 + inset_h - 2}" width="{w - 20}" height="2" fill="{BEVEL_LIGHT}"/>
  <rect x="{10 + w - 20 - 2}" y="34" width="2" height="{inset_h}" fill="{BEVEL_LIGHT}"/>
{chr(10).join(cells_svg)}
  <rect x="12" y="36" width="{w - 24}" height="{inset_h - 4}" fill="url(#scan)"/>
</svg>
"""


def render_showcase_card_svg(card: ShowcaseCard) -> str:
    """Render a clickable 438x196 Win95 Neon Cyan CRT Engineering Showcase Card."""
    w, h = 438, 196
    iw, ih = w - 20, h - 44  # 418 x 152

    # Right titlebar badge pill
    badge_w = _pill_width(card.badge_text, font_size=10.0, pad_x=14)
    badge_x = w - 10 - badge_w
    badge_cx = badge_x + badge_w / 2.0

    # Inset tag pill
    tag_w = _pill_width(card.tag_text, font_size=10.0, pad_x=16)
    tag_x = 22
    tag_cx = tag_x + tag_w / 2.0

    # Technical bullet lines (bullet '>' at x=22, body & continuations aligned at x=35)
    lines_svg: list[str] = []
    line_y0 = 81
    line_dy = 19
    for idx, raw_line in enumerate(card.lines):
        y = line_y0 + idx * line_dy
        if raw_line.startswith("> "):
            rest = raw_line[2:]
            styled_rest = _render_styled_card_text(rest, TEXT_BRIGHT)
            lines_svg.append(
                f'  <text x="22" y="{y}" fill="{card.accent_color}" font-size="11" font-weight="700">&gt;</text>\n'
                f'  <text x="35" y="{y}" font-size="11">{styled_rest}</text>'
            )
        elif raw_line.startswith("  "):
            rest = raw_line[2:]
            styled_rest = _render_styled_card_text(rest, TEXT_MUTED)
            lines_svg.append(
                f'  <text x="35" y="{y}" font-size="11">{styled_rest}</text>'
            )
        else:
            styled = _render_styled_card_text(raw_line, TEXT_BRIGHT)
            lines_svg.append(f'  <text x="22" y="{y}" font-size="11">{styled}</text>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
{SCANLINE_DEFS}
  <style>
    text {{ font-family: {FONT_STACK}; }}
  </style>
  <!-- Window outer fill & 2px Win95 bevel -->
  <rect width="{w}" height="{h}" fill="{BG_OUTER}"/>
  <rect x="0" y="0" width="{w}" height="2" fill="{BEVEL_LIGHT}"/>
  <rect x="0" y="0" width="2" height="{h}" fill="{BEVEL_LIGHT}"/>
  <rect x="0" y="{h - 2}" width="{w}" height="2" fill="{BEVEL_DARK}"/>
  <rect x="{w - 2}" y="0" width="2" height="{h}" fill="{BEVEL_DARK}"/>

  <!-- Titlebar -->
  <rect x="2" y="2" width="{w - 4}" height="26" fill="url(#tb)"/>
  <rect x="2" y="27" width="{w - 4}" height="1" fill="{BEVEL_LIGHT}"/>
  <rect x="11" y="11" width="7" height="7" fill="{card.led_color}"/>
  <text x="25" y="19" fill="{TEXT_SOFT}" font-size="11.5" font-weight="700">{xml_escape(card.title)}</text>
  <rect x="{badge_x}" y="6" width="{badge_w}" height="17" fill="{card.badge_bg}" stroke="{card.badge_border}" stroke-width="1"/>
  <text x="{badge_cx:.1f}" y="18" fill="{card.badge_color}" font-size="10" font-weight="700" text-anchor="middle">{xml_escape(card.badge_text)}</text>

  <!-- Inset panel -->
  <rect x="10" y="34" width="{iw}" height="{ih}" fill="{BG_INSET}"/>
  <rect x="10" y="34" width="{iw}" height="2" fill="{INSET_DARK}"/>
  <rect x="10" y="34" width="2" height="{ih}" fill="{INSET_DARK}"/>
  <rect x="10" y="{34 + ih - 2}" width="{iw}" height="2" fill="{BEVEL_LIGHT}"/>
  <rect x="{10 + iw - 2}" y="34" width="2" height="{ih}" fill="{BEVEL_LIGHT}"/>

  <!-- Tag pill & repo scope -->
  <rect x="{tag_x}" y="44" width="{tag_w}" height="18" fill="{card.tag_bg}" stroke="{card.tag_color}" stroke-opacity="0.65" stroke-width="1"/>
  <text x="{tag_cx:.1f}" y="56.5" fill="{card.tag_color}" font-size="10" font-weight="700" text-anchor="middle">{xml_escape(card.tag_text)}</text>
  <text x="416" y="56.5" fill="{TEXT_DIM}" font-size="10" text-anchor="end">{xml_escape(card.repo_label)}</text>

  <!-- Technical highlights -->
{chr(10).join(lines_svg)}

  <!-- Footer status bar -->
  <line x1="22" y1="154" x2="416" y2="154" stroke="{BORDER_SUBTLE}" stroke-dasharray="4 4"/>
  <rect x="22" y="166" width="5" height="5" fill="{card.status_color}"/>
  <text x="32" y="172" fill="{card.status_color}" font-size="10" font-weight="700">{xml_escape(card.status_text)}</text>
  <text x="416" y="172" fill="{CYAN}" font-size="10" font-weight="700" text-anchor="end">{xml_escape(card.cta_text)}</text>

  <!-- CRT scanlines -->
  <rect x="12" y="36" width="{iw - 4}" height="{ih - 4}" fill="url(#scan)"/>
</svg>
"""


# ---------------------------------------------------------------------------
# Built-in Validation & Main Entrypoint
# ---------------------------------------------------------------------------


def validate_outputs(outputs: dict[str, str]) -> list[str]:
    """Validate XML well-formedness and conservative monospace bounding widths."""
    errors: list[str] = []
    for name, content in outputs.items():
        try:
            ET.fromstring(content)
        except ET.ParseError as exc:
            errors.append(f"{name}: XML parse error: {exc}")

    # Conservative width check for terminal rows (value x=118..600 -> 482px at fs=15)
    for row in TERMINAL_CONFIG["rows"]:
        est_px = len(row["value"]) * 15 * 0.61
        if 118 + est_px > 600:
            errors.append(
                f"terminal.svg: row '{row['key']}' too wide ({len(row['value'])} chars, est {118 + est_px:.1f}px > 600px)"
            )

    # Conservative width check for showcase card lines (body x=35..416 at fs=11)
    for card in SHOWCASE_CARDS:
        for i, line in enumerate(card.lines, 1):
            start_x = 35 if (line.startswith("> ") or line.startswith("  ")) else 22
            body = line[2:] if start_x == 35 else line
            est_px = len(body) * 11 * 0.61
            if start_x + est_px > 416:
                errors.append(
                    f"{card.filename}: line {i} too wide ({len(line)} chars, est {start_x + est_px:.1f}px > 416px)"
                )

    return errors


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, str] = {
        "terminal.svg": render_terminal_svg(TERMINAL_CONFIG),
        BTN_PRS_CONFIG["filename"]: render_btn_svg(BTN_PRS_CONFIG),
        BTN_TELEGRAM_CONFIG["filename"]: render_btn_svg(BTN_TELEGRAM_CONFIG),
        BTN_LINKEDIN_CONFIG["filename"]: render_btn_svg(BTN_LINKEDIN_CONFIG),
        "tools_grid.svg": render_tools_grid_svg(TOOLS_CONFIG),
    }
    for card in SHOWCASE_CARDS:
        outputs[card.filename] = render_showcase_card_svg(card)

    errors = validate_outputs(outputs)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    for filename, svg_text in outputs.items():
        target = ASSETS_DIR / filename
        target.write_text(svg_text, encoding="utf-8")
        print(f"Wrote {target.relative_to(ROOT)} ({len(svg_text)} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
