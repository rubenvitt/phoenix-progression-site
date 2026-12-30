#!/usr/bin/env python3
"""Generates the zoom diagram (Ära down to Tag) and injects it into index.html.

Usage: python3 scripts/zoom.py
"""
from pathlib import Path

INDEX = Path(__file__).resolve().parent.parent / "index.html"
START, END = "<!-- zoom:start -->", "<!-- zoom:end -->"

X0, X1 = 200, 990
W = X1 - X0
H = 34
ROW_GAP = 104
ROWS = ["Phönix-Ära", "Flug", "Feuer", "Ein Tag"]
SPANS = ["5 Jahre", "1 Jahr", "7 Tage", "12 Stunden"]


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


def flight_weeks(x, w, yy, h):
    """52 weeks: four times 12 weeks of storm and 1 week of ash."""
    unit = w / 52
    out = []
    for s in range(4):
        out.append(rect(x + s * 13 * unit, yy, 12 * unit, h, "c-storm"))
        out.append(rect(x + (s * 13 + 12) * unit, yy, unit, h, "c-ash"))
    return out


def build():
    for i, (name, span) in enumerate(zip(ROWS, SPANS)):
        ROW_PARTS[i].append(text(0, y(i) + 15, name, "z-name", "start"))
        ROW_PARTS[i].append(text(0, y(i) + 33, span, "z-span", "start"))

    # Ära: 5 Flüge
    parts = ROW_PARTS[0]
    gap, fw = 8, (W - 4 * 8) / 5
    for f in range(5):
        x = X0 + f * (fw + gap)
        parts += flight_weeks(x, fw, y(0), H)
        parts.append(text(x + fw / 2, y(0) + H + 18, f"Flug {f + 1}", "z-tick"))
    a = X0 + 1 * (fw + gap)
    parts.append(zoom(0, a, a + fw))

    # Flug: 52 weeks, 4 storms with ash
    parts = ROW_PARTS[1]
    gap, ww = 2, (W - 51 * 2) / 52
    for wk in range(52):
        cls = "c-ash" if wk % 13 == 12 else "c-storm"
        parts.append(rect(X0 + wk * (ww + gap), y(1), ww, H, cls))
    mid = lambda a, b: X0 + (a * (ww + gap) + b * (ww + gap) - gap) / 2
    for s in range(4):
        parts.append(text(mid(s * 13, s * 13 + 12), y(1) + H + 18, f"Feuersturm {s + 1}", "z-tick"))
    focus_w = 2
    a = X0 + focus_w * (ww + gap)
    parts.append(zoom(1, a, a + ww))

    # Feuer: 7 days, with the moments of the Wochenseite
    parts = ROW_PARTS[2]
    gap, dw = 6, (W - 6 * 6) / 7
    for d, lab in enumerate(["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]):
        x = X0 + d * (dw + gap)
        parts.append(rect(x, y(2), dw, H, "c-week" if d < 5 else "c-rest"))
        parts.append(text(x + dw / 2, y(2) + 22, lab, "z-in" if d < 5 else "z-in-rest"))
    dx = lambda d: X0 + d * (dw + gap) + dw / 2
    parts.append(text(dx(0), y(2) + H + 18, "Wochenseite", "z-tick"))
    parts.append(text(dx(2), y(2) + H + 18, "Stimmt der Fokus?", "z-tick"))
    parts.append(text((dx(5) + dx(6)) / 2, y(2) + H + 18, "Beleg und Entscheidung", "z-tick"))
    a = X0 + 1 * (dw + gap)
    parts.append(zoom(2, a, a + dw))

    # Tag: 07:00-19:00, Morgenblick at 7:30, one Flamme on demand
    parts = ROW_PARTS[3]
    hx = lambda h: X0 + h / 12 * W - 7 / 12 * W
    parts.append(rect(X0, y(3), W, H, "c-rest"))
    parts.append(rect(hx(7.5), y(3), 6, H, "c-spark"))
    parts.append(text(hx(7.5) + 12, y(3) + 22, "Morgenblick, 2 Minuten", "z-in-rest", "start"))
    parts.append(rect(hx(11), y(3), hx(13) - hx(11), H, "c-flame"))
    parts.append(text((hx(11) + hx(13)) / 2, y(3) + 22, "Flamme, auf Abruf", "z-in"))
    for h in range(8, 19, 2):
        parts.append(text(hx(h), y(3) + H + 18, f"{h}:00", "z-tick"))

    # rows and funnels alternate, so the load animation can zoom in top to bottom
    groups = []
    for i, row in enumerate(ROW_PARTS):
        groups.append(f'<g class="row" style="--i:{i}">' + "".join(row) + "</g>")
        if i < len(FUNNELS):
            groups.append(f'<g class="fun" style="--i:{i}">' + FUNNELS[i] + "</g>")

    height = y(3) + H + 30
    return (
        f'<svg class="zoom" viewBox="0 0 1000 {height}" role="img" aria-labelledby="zoom-t zoom-d">\n'
        '<title id="zoom-t">Die Ebenen der Phönix-Progression, ineinander gezoomt</title>\n'
        '<desc id="zoom-d">Fünf Jahre Ära bestehen aus fünf Flügen. Ein Flug ist ein Jahr mit vier Feuerstürmen '
        'zu je zwölf Wochen, auf jeden folgt eine Woche Aschezeit. Eine Woche ist ein Feuer: montags entsteht die Wochenseite, '
        'mittwochs kommt die Frage, ob der Fokus noch stimmt, am Wochenende folgen Beleg und Entscheidung. '
        'Ein Tag beginnt mit einem Morgenblick von zwei Minuten, eine Flamme gibt es nur bei Bedarf.</desc>\n'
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
