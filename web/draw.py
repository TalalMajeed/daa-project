"""Small SVG drawing helpers, so every slide is drawn by Python and stays sharp at any size.

Coordinates run from (60, 9.5) to (1145, 619.8): one slide, 16:9.
"""

from __future__ import annotations

from html import escape

GREEN, INK, GREY, GOLD, PALE, EDGE = "#0B7A3B", "#1C191A", "#5F5D5E", "#E0A800", "#E8F4EC", "#6EBD8C"
COIN, COIN_EDGE, LINE = "#F5C542", "#C98F00", "#D5E0DA"
X0, Y0, W, H = 60, 9.5, 1085, 610.3


def svg(body: str, y: float = Y0, h: float = H, label: str = "") -> str:
    return (f'<svg class="slide" viewBox="{X0} {y} {W} {h}" role="img" aria-label="{escape(label)}" '
            f'xmlns="http://www.w3.org/2000/svg">{body}</svg>')


def text(x, y, s, size=17, weight=500, fill=INK, anchor="start", extra="", lead=1.2) -> str:
    """Text whose baseline sits at y. Newlines start a new line."""
    out = []
    for i, line in enumerate(str(s).split("\n")):
        out.append(f'<text x="{x}" y="{y + i * size * lead:.1f}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{fill}" text-anchor="{anchor}" xml:space="preserve" {extra}>{escape(line)}</text>')
    return "".join(out)


def mid(x, y, s, size=17, weight=600, fill=INK) -> str:
    """Text centred on the point (x, y)."""
    return text(x, y + size * 0.35, s, size, weight, fill, "middle")


def rect(x, y, w, h, fill=PALE, stroke=EDGE, r=6, sw=1.2, extra="") -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def line(x1, y1, x2, y2, stroke=GREEN, sw=2.0, extra="") -> str:
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def circle(x, y, r, fill=COIN, stroke=COIN_EDGE, sw=1.6, extra="") -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def path(d, stroke=GREEN, sw=2.0, fill="none", extra="") -> str:
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def coin(x, y, value, r=19, size=16) -> str:
    return circle(x, y, r) + mid(x, y, value, size, 700)


def pill(x, y, w, value, on=False, h=35, size=16) -> str:
    """Rounded chip with its top left corner at (x, y)."""
    box = rect(x, y, w, h, GREEN if on else "#FFFFFF", GREEN if on else LINE, h / 2)
    return box + mid(x + w / 2, y + h / 2, value, size, 600, "#FFFFFF" if on else INK)


def arrow(x1, x2, y) -> str:
    """Horizontal arrow from x1 to x2 (either direction)."""
    d = 1 if x2 > x1 else -1
    return line(x1, y, x2 - 8 * d, y) + path(f"M{x2} {y}l{-12 * d} -6v12z", "none", 0, GREEN)


ICONS = {  # 24 x 24 outlines
    "bolt": "M13 2 3 14h9l-1 8 10-12h-9z",
    "grid": "M3 5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zM3 9h18M3 15h18M9 3v18M15 3v18",
    "fork": "M9 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM21 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM15 19a3 3 0 1 1-6 0 3 3 0 0 1 6 0z"
            "M6 8v2a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V8M12 12v4",
    "search": "M19 11a8 8 0 1 1-16 0 8 8 0 0 1 16 0zM21 21l-4.3-4.3",
    "bag": "M5 8h14l1 13H4zM8.500 8V6a3.500 3.500 0 0 1 7 0v2",
    "bill": "M5 2h14v20l-3-2-2 2-2-2-2 2-2-2-3 2zM9 7h6M9 11h6M9 15h6",
    "cash": "M2 6h20v12H2zM15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM5.500 12h.01M18.500 12h.01",
}


def icon(name, x, y, size=24, stroke=GREEN) -> str:
    """Icon centred on (x, y)."""
    s = size / 24
    return (f'<g transform="translate({x - size / 2} {y - size / 2}) scale({s:.3f})" stroke-linecap="round" '
            f'stroke-linejoin="round">{path(ICONS[name], stroke, 2)}</g>')


def badge(name, x, y, r=23.5) -> str:
    return circle(x, y, r, GREEN, "none") + icon(name, x, y, r, "#FFFFFF")


def banknote(x, y, w, h, angle, fill, frame, seal, seal_ring, marks, value="") -> str:
    """Banknote centred on (x, y)."""
    a, b = -w / 2, -h / 2
    out = rect(a, b, w, h, fill, "none", h * 0.09)
    out += rect(a + h * .07, b + h * .07, w - h * .14, h * .86, "none", frame, h * .05, h * .013)
    cx = a + w * .25
    out += circle(cx, 0, h * .29, seal, "none") + circle(cx, 0, h * .22, "none", seal_ring, h * .022)
    for i, length in enumerate((.37, .29, .37)):
        yy = (i - 1) * h * .175
        out += line(a + w * .53, yy, a + w * (.53 + length), yy, marks, h * .035, 'stroke-linecap="round"')
    if value:
        out += mid(a + w * .72, 0, value, h * .36, 700, "#4A3500")
    return f'<g transform="translate({x} {y}) rotate({angle})">{out}</g>'


def coin_stack(x, top, r, n) -> str:
    """Pile of n coins; (x, top) is the centre of the top face."""
    ry, step = r * .33, r * .3
    out = ""
    for i in reversed(range(n)):
        y = top + i * step
        out += path(f"M{x - r} {y}v{step * .5}a{r} {ry} 0 0 0 {2 * r} 0v{-step * .5}z", COIN_EDGE, 1.6, COIN_EDGE)
        out += f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{ry}" fill="{COIN}" stroke="{COIN_EDGE}" stroke-width="1.8"/>'
    return out
