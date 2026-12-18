#!/usr/bin/env python3
"""Gera banner.svg: um céu em pixel-art com lua, estrelas, um morceguinho e o meu nome.

Sem dependências. Rode `python3 gerar.py` e o banner.svg é reescrito.
"""
import math
import random
from pathlib import Path

W, H = 1200, 420
rnd = random.Random(7)

# paleta
SKY_TOP, SKY_BOTTOM = "#07060d", "#1b1233"
INK, LILAC, VIOLET, PLUM = "#f2edff", "#d9bcff", "#aa80ee", "#5a398d"
MUTED = "#a99bc4"

FONT = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.###.",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": ".###.|..#..|..#..|..#..|..#..|..#..|.###.",
    "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "·": ".....|.....|.....|..#..|.....|.....|.....",
    " ": ".....|.....|.....|.....|.....|.....|.....",
}

BAT_UP = [
    "w...........w",
    "ww..b...b..ww",
    "www.bbbbb.www",
    ".wwwbebebwww.",
    "..wwbbbbbww..",
    ".....bbb.....",
    "......b......",
]
BAT_DOWN = [
    "....b...b....",
    "....bbbbb....",
    "....bebeb....",
    ".wwwbbbbbwww.",
    "wwwwwbbbwwwww",
    "ww.ww.b.ww.ww",
    "w...........w",
]
BAT_COLORS = {"w": "#5a398d", "b": "#8754b7", "e": "#fcabbb"}


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def text_rects(s, x0, y0, cell, gap=1):
    """Converte texto em retângulos, juntando pixels vizinhos da mesma linha."""
    out, x = [], x0
    for ch in s:
        rows = FONT[ch].split("|")
        for r, row in enumerate(rows):
            c = 0
            while c < 5:
                if row[c] == "#":
                    start = c
                    while c < 5 and row[c] == "#":
                        c += 1
                    out.append((x + start * cell, y0 + r * cell, (c - start) * cell, cell))
                else:
                    c += 1
        x += (5 + gap) * cell
    return out


def text_width(s, cell, gap=1):
    return len(s) * (5 + gap) * cell - gap * cell


def sprite(rows, cell, colors):
    return "".join(
        rect(c * cell, r * cell, cell, cell, colors[ch])
        for r, row in enumerate(rows)
        for c, ch in enumerate(row)
        if ch != "."
    )


def moon(cx, cy, radius, cell):
    """Lua em pixels, iluminada de cima/direita, com crateras."""
    craters = [(-4, -3, 2.6), (3, 4, 3.2), (5, -6, 1.6), (-6, 5, 1.8)]
    parts = []
    n = radius
    for gy in range(-n, n + 1):
        for gx in range(-n, n + 1):
            d = math.hypot(gx, gy)
            if d > n + 0.3:
                continue
            light = (gx * 0.55 - gy * 0.75) / n  # -1 .. 1
            if d > n - 0.9:
                tone = 2  # borda
            elif light > 0.35:
                tone = 0
            elif light > -0.25:
                tone = 1
            else:
                tone = 2
            for kx, ky, kr in craters:
                if math.hypot(gx - kx, gy - ky) <= kr:
                    tone = min(tone + 1, 3)
            color = ["#f1e6ff", "#d9bcff", "#a98bd6", "#7d62a8"][tone]
            parts.append(rect(cx + gx * cell, cy + gy * cell, cell, cell, color))
    return "".join(parts)


def ridge(seed, base, amp, cell, color):
    r = random.Random(seed)
    phases = [r.uniform(0, math.tau) for _ in range(3)]
    cols = []
    for i in range(W // cell + 1):
        x = i * cell
        h = (
            math.sin(x / 210 + phases[0]) * 0.55
            + math.sin(x / 97 + phases[1]) * 0.3
            + math.sin(x / 41 + phases[2]) * 0.15
        )
        top = base - round(h * amp / cell) * cell
        cols.append(rect(x, top, cell, H - top, color))
    return "".join(cols)


def build():
    o = []
    o.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Gustavo Maquias" shape-rendering="crispEdges">'
    )
    o.append(
        "<style>"
        ".tw{animation:tw 3.2s steps(2,jump-none) infinite}"
        "@keyframes tw{0%,100%{opacity:1}50%{opacity:.15}}"
        ".fly{animation:fly 22s linear infinite}"
        "@keyframes fly{"
        "0%{transform:translate(-90px,150px)}"
        "12%{transform:translate(180px,100px)}"
        "24%{transform:translate(460px,150px)}"
        "36%{transform:translate(760px,95px)}"
        "48%{transform:translate(1000px,140px)}"
        "60%,100%{transform:translate(1300px,90px)}}"
        ".fa{animation:fa .36s steps(1) infinite}.fb{animation:fb .36s steps(1) infinite}"
        "@keyframes fa{0%{opacity:1}50%{opacity:0}}@keyframes fb{0%{opacity:0}50%{opacity:1}}"
        ".cur{animation:cur 1.1s steps(1) infinite}@keyframes cur{50%{opacity:0}}"
        ".glow{animation:glow 6s ease-in-out infinite alternate}@keyframes glow{from{opacity:.55}to{opacity:1}}"
        "@media (prefers-reduced-motion:reduce){.tw,.fly,.fa,.fb,.cur,.glow{animation:none}.fly{transform:translate(760px,95px)}.fb{opacity:0}}"
        "</style>"
    )
    o.append(
        "<defs>"
        f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY_TOP}"/><stop offset="1" stop-color="{SKY_BOTTOM}"/></linearGradient>'
        '<radialGradient id="halo"><stop offset="0" stop-color="#aa80ee" stop-opacity=".45"/><stop offset=".5" stop-color="#6b3fb5" stop-opacity=".14"/><stop offset="1" stop-color="#6b3fb5" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="0" y1="90" x2="0" y2="270"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{LILAC}"/></linearGradient>'
        "</defs>"
    )
    o.append('<g clip-path="url(#clip)">')
    o.append(rect(0, 0, W, H, "url(#sky)"))

    # lua + halo
    mcx, mcy, mcell, mr = 930, 165, 8, 12
    o.append(f'<circle class="glow" cx="{mcx + 4}" cy="{mcy + 4}" r="260" fill="url(#halo)" shape-rendering="auto"/>')

    # estrelas (evitando a lua e o nome)
    stars = []
    for _ in range(90):
        x, y = rnd.randrange(0, W, 4), rnd.randrange(0, 300, 4)
        if math.hypot(x - mcx, y - mcy) < mr * mcell + 30:
            continue
        if 60 < x < 560 and 80 < y < 330:
            continue
        stars.append((x, y))
    for i, (x, y) in enumerate(stars):
        size = rnd.choice([2, 2, 2, 4])
        color = rnd.choice([INK, LILAC, LILAC, "#9ccec9"])
        if i % 9 == 0:  # estrela em cruz
            g = (
                rect(x, y - 4, 4, 12, color) + rect(x - 4, y, 12, 4, color)
            )
            o.append(f'<g class="tw" style="animation-delay:-{rnd.uniform(0, 3.2):.2f}s">{g}</g>')
        elif rnd.random() < 0.4:
            o.append(rect(x, y, size, size, color, f' class="tw" style="animation-delay:-{rnd.uniform(0, 3.2):.2f}s"'))
        else:
            o.append(rect(x, y, size, size, color, f' opacity="{rnd.uniform(.3, .8):.2f}"'))

    o.append(moon(mcx, mcy, mr, mcell))

    # morcego
    o.append('<g class="fly" transform="translate(760 95)"><g>')
    o.append(f'<g class="fa">{sprite(BAT_UP, 5, BAT_COLORS)}</g>')
    o.append(f'<g class="fb">{sprite(BAT_DOWN, 5, BAT_COLORS)}</g>')
    o.append("</g></g>")

    # montanhas
    o.append(ridge(3, 352, 60, 8, "#2a1d4a"))
    o.append(ridge(11, 392, 36, 8, "#150e28"))

    # nome
    cell, x0 = 11, 72
    for line, y in (("GUSTAVO", 92), ("MAQUIAS", 186)):
        shadow = "".join(rect(x + cell // 2, yy + cell // 2, w, h, PLUM) for x, yy, w, h in text_rects(line, x0, y, cell))
        front = "".join(rect(x, yy, w, h, "url(#name)") for x, yy, w, h in text_rects(line, x0, y, cell))
        o.append(shadow + front)

    sub = "DEV · LINUX · RUST · JAVA"
    sc, sy = 3, 298
    o.append("".join(rect(x, y, w, h, MUTED) for x, y, w, h in text_rects(sub, x0, sy, sc)))
    o.append(rect(x0 + text_width(sub, sc) + 3 * sc, sy, 5 * sc, 7 * sc, VIOLET, ' class="cur"'))

    o.append("</g></svg>")
    return "".join(o)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "banner.svg"
    out.write_text(build() + "\n", encoding="utf-8")
    print(f"ok: {out}")
