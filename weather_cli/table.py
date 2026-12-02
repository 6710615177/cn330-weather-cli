"""วาดตารางข้อความง่าย ๆ ที่จัดคอลัมน์ภาษาไทยได้ตรง (สระบน/ล่างและวรรณยุกต์ไม่กินที่)"""

from __future__ import annotations

import unicodedata


def display_width(text: str) -> int:
    width = 0
    for ch in text:
        if unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Me", "Cf"):
            continue
        width += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return width


def _pad(text: str, width: int) -> str:
    return text + " " * (width - display_width(text))


def render_table(headers: list[str], rows: list[list[str]]) -> str:
    widths = [display_width(h) for h in headers]
    for row in rows:
        widths = [max(w, display_width(cell)) for w, cell in zip(widths, row)]

    def line(cells: list[str]) -> str:
        return "│ " + " │ ".join(_pad(c, w) for c, w in zip(cells, widths)) + " │"

    def border(left: str, mid: str, right: str) -> str:
        return left + mid.join("─" * (w + 2) for w in widths) + right

    out = [border("┌", "┬", "┐"), line(headers), border("├", "┼", "┤")]
    out += [line(r) for r in rows]
    out.append(border("└", "┴", "┘"))
    return "\n".join(out)
