#!/usr/bin/env python3
"""Generates the zoom diagram (Ära down to Scheit) and injects it into index.html.

Usage: python3 scripts/zoom.py
"""
from pathlib import Path

INDEX = Path(__file__).resolve().parent.parent / "index.html"
START, END = "<!-- zoom:start -->", "<!-- zoom:end -->"

X0, X1 = 200, 990
W = X1 - X0
H = 34
ROW_GAP = 104
ROWS = ["Phönix-Ära", "Phönix-Zyklus", "1-Wochen-Feuer", "Ein Tag", "Flamme"]
SPANS = ["5 Jahre", "6 Monate", "7 Tage", "12 Stunden", "2 Stunden"]


def y(row):
    return 24 + row * ROW_GAP


def rect(x, yy, w, h, cls, extra=""):
    return f'<rect x="{x:.1f}" y="{yy}" width="{max(w, 0.5):.1f}" height="{h}" class="{cls}"{extra}/>'


def text(x, yy, s, cls, anchor="middle"):
    return f'<text x="{x:.1f}" y="{yy}" class="{cls}" text-anchor="{anchor}">{s}</text>'


ROW_PARTS = [[] for _ in ROWS]
FUNNELS = []


def zoom(row, a, b):
    """Funnel from segment [a, b] of a row to the full width of the next row; returns the focus frame."""
    top, bot = y(row) + H, y(row + 1)
    FUNNELS.append(f'<polygon points="{a:.1f},{top} {b:.1f},{top} {X1},{bot} {X0},{bot}" class="funnel"/>')
    return rect(a, y(row), b - a, H, "focus")


def cycle_weeks(x, w, yy, h):
    """26 weeks: 12 fire, 1 ash, 12 fire, 1 ash."""
    unit = w / 26
    out = []
    for start, n, cls in [(0, 12, "c-storm"), (12, 1, "c-ash"), (13, 12, "c-storm"), (25, 1, "c-ash")]:
        out.append(rect(x + start * unit, yy, n * unit, h, cls))
    return out


def build():
    for i, (name, span) in enumerate(zip(ROWS, SPANS)):
        ROW_PARTS[i].append(text(0, y(i) + 15, name, "z-name", "start"))
        ROW_PARTS[i].append(text(0, y(i) + 33, span, "z-span", "start"))

    # Ära: 10 cycles
    parts = ROW_PARTS[0]
    gap, cw = 6, (W - 9 * 6) / 10
    for c in range(10):
        parts += cycle_weeks(X0 + c * (cw + gap), cw, y(0), H)
    for yr in range(5):
        parts.append(text(X0 + (yr * 2 + 1) * (cw + gap) - gap / 2, y(0) + H + 18, f"Jahr {yr + 1}", "z-tick"))
    focus_c = 3
    a = X0 + focus_c * (cw + gap)
    parts.append(zoom(0, a, a + cw))

    parts = ROW_PARTS[1]
    # Zyklus: 26 weeks
    gap, ww = 3, (W - 25 * 3) / 26
    for wk in range(26):
        cls = "c-ash" if wk in (12, 25) else "c-storm"
        parts.append(rect(X0 + wk * (ww + gap), y(1), ww, H, cls))
    mid = lambda a, b: X0 + (a * (ww + gap) + b * (ww + gap) - gap) / 2
    parts.append(text(mid(0, 12), y(1) + H + 18, "Feuersturm, 12 Wochen", "z-tick"))
    parts.append(text(mid(12, 13), y(1) + H + 18, "Asche", "z-tick"))
    parts.append(text(mid(13, 25), y(1) + H + 18, "Feuersturm, 12 Wochen", "z-tick"))
    parts.append(text(mid(25, 26), y(1) + H + 18, "Asche", "z-tick"))
    focus_w = 3
    a = X0 + focus_w * (ww + gap)
    parts.append(zoom(1, a, a + ww))

    parts = ROW_PARTS[2]
    # Feuer: 7 days
    gap, dw = 6, (W - 6 * 6) / 7
    for d, lab in enumerate(["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]):
        x = X0 + d * (dw + gap)
        parts.append(rect(x, y(2), dw, H, "c-week" if d < 5 else "c-rest"))
        parts.append(text(x + dw / 2, y(2) + 22, lab, "z-in" if d < 5 else "z-in-rest"))
    a = X0 + 1 * (dw + gap)
    parts.append(zoom(2, a, a + dw))

    parts = ROW_PARTS[3]
    # Tag: 07:00-19:00, Flammen 9-11 und 14-16
    hx = lambda h: X0 + (h - 7) / 12 * W
    parts.append(rect(X0, y(3), W, H, "c-rest"))
    for s in (9, 14):
        parts.append(rect(hx(s), y(3), hx(s + 2) - hx(s), H, "c-flame"))
    for h in range(8, 19, 2):
        parts.append(text(hx(h), y(3) + H + 18, f"{h}:00", "z-tick"))
    parts.append(zoom(3, hx(9), hx(11)))

    parts = ROW_PARTS[4]
    # Flamme: 4 Scheite à 25 min + 5 min Pause
    mx = lambda m: X0 + m / 120 * W
    for f in range(4):
        parts.append(rect(mx(f * 30), y(4), mx(25) - X0, H, "c-spark"))
        parts.append(rect(mx(f * 30 + 25), y(4), mx(5) - X0, H, "c-rest"))
        parts.append(text(mx(f * 30 + 12.5), y(4) + 22, f"Scheit {f + 1}", "z-in"))
    parts.append(text(mx(120), y(4) + H + 18, "je 25 Minuten Arbeit, 5 Minuten Pause", "z-tick", "end"))

    # rows and funnels alternate, so the load animation can zoom in top to bottom
    groups = []
    for i, row in enumerate(ROW_PARTS):
        groups.append(f'<g class="row" style="--i:{i}">' + "".join(row) + "</g>")
        if i < len(FUNNELS):
            groups.append(f'<g class="fun" style="--i:{i}">' + FUNNELS[i] + "</g>")

    height = y(4) + H + 30
    return (
        f'<svg class="zoom" viewBox="0 0 1000 {height}" role="img" aria-labelledby="zoom-t zoom-d">\n'
        '<title id="zoom-t">Die Zeitebenen der Phönix-Progression, ineinander gezoomt</title>\n'
        '<desc id="zoom-d">Fünf Jahre Ära bestehen aus zehn Zyklen. Ein Zyklus hat 26 Wochen: '
        'zwölf Wochen Feuersturm, eine Woche Aschezeit, noch einmal zwölf Wochen Feuersturm und eine Woche Aschezeit. '
        'Eine Woche ist ein 1-Wochen-Feuer mit fünf Arbeitstagen. Ein Tag enthält zwei Flammen zu je zwei Stunden. '
        'Eine Flamme besteht aus vier Scheiten zu je 25 Minuten mit fünf Minuten Pause.</desc>\n'
        + "\n".join(groups) + "\n</svg>"
    )


def main():
    html = INDEX.read_text()
    assert html.count(START) == 1 and html.count(END) == 1, "markers must occur once"
    head, rest = html.split(START, 1)
    _, tail = rest.split(END, 1)
    INDEX.write_text(f"{head}{START}\n{build()}\n{END}{tail}")


if __name__ == "__main__":
    main()
