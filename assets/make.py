# /// script
# dependencies = ["fonttools"]
# ///
"""The pictures of README.md: `uv run assets/make.py`. The program doesn't need them.

SVG with CSS animation, letters as outlines, still under prefers-reduced-motion."""
import pathlib, re, subprocess
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = pathlib.Path(__file__).parent
BLUE, DEEP, INK, WHITE, SHADE, TYPO, TYPO_SHADE = "#1f49e0", "#1637b0", "#0f172c", "#ffffff", "#b9c7f7", "#ffc02e", "#b77f00"
THEMES = {"light": dict(ink="#1f2328", soft="#59636e", line="#d1d9e0", mark="#1f49e0", on="#ffffff"),
          "dark": dict(ink="#f0f6fc", soft="#9198a1", line="#3d444d", mark="#7d9bff", on="#0d1117")}


def face(style):
    path = subprocess.check_output(["fc-match", "-f", "%{file}", f"Nimbus Sans Narrow:{style}:fontformat=CFF"], text=True)
    f = TTFont(path)
    return f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm


FACES = {"bold": face("bold"), "regular": face("regular")}


def text(s, x, y, size, fill, style="regular", anchor="start"):
    glyphs, cmap, upm = FACES[style]
    k = size / upm
    width = sum(glyphs[cmap[ord(c)]].width for c in s) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = glyphs[cmap[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', width


def svg(name, w, h, css, body, title):
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}" if css else ""
    style = f"<style>{css}{still}</style>" if css else ""
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><title>{title}</title>{style}{body}</svg>\n')


def banner():
    """The word gets three typos, each one edit away: a letter to replace, one to leave out, one to put in."""
    W, H, P, LOOP, Y = 1280, 420, 100, 15.0, 118
    WORD = "TYPOCALYPSE"
    x0 = (W - len(WORD) * P) / 2
    pct = lambda s: f"{s / LOOP * 100:.2f}".rstrip("0").rstrip(".") + "%"
    css, body = [], [f'<rect width="{W}" height="{H}" fill="{BLUE}"/><rect y="{H - 40}" width="{W}" height="40" fill="{DEEP}"/>']

    def key(name, letter, x, frames, typo=False, hidden=False):
        """`frames`: (second, dx, dy, degrees, opacity, easing towards the next one)."""
        steps = "".join(f"{pct(s)}{{transform:translate({dx:g}px,{dy:g}px) rotate({r:g}deg);opacity:{o:g};animation-timing-function:{e}}}"
                        for s, dx, dy, r, o, e in frames)
        css.append(f"@keyframes {name}{{{steps}}}")
        top, side = (TYPO, TYPO_SHADE) if typo else (WHITE, SHADE)
        body.append(f'<g transform="translate({x + P / 2:g},{Y + 60})"><g class="k" style="animation-name:{name}"{" opacity=" + chr(34) + "0" + chr(34) if hidden else ""}>'
                    f'<rect x="-46" y="-56" width="92" height="124" rx="13" fill="{side}"/>'
                    f'<rect x="-46" y="-60" width="92" height="112" rx="13" fill="{top}"/>'
                    + text(letter, 0, 26, 84, INK, "bold", "middle")[0] + "</g></g>")

    css.append(f".k{{animation:{LOOP}s linear infinite}}")
    OUTC, FALL, MOVE = "cubic-bezier(.2,.9,.25,1.25)", "cubic-bezier(.5,0,.9,.5)", "cubic-bezier(.5,0,.1,1)"
    floor = H - 40 - 46 - (Y + 60)  # where a fallen key lies, seen from its place in the word

    def shifted(i):
        """The letters make room for the second L, then close the gap where the first one is missing."""
        two, gap = (-P / 2 if i < 7 else P / 2), (P / 2 if i < 6 else -P / 2)
        return [(5.6, 0, 0, 0, 1, MOVE), (5.95, two, 0, 0, 1, "linear"), (7.7, two, 0, 0, 1, MOVE), (8.1, 0, 0, 0, 1, "linear"),
                (10.7, 0, 0, 0, 1, MOVE), (11.05, gap, 0, 0, 1, "linear"), (12.4, gap, 0, 0, 1, MOVE), (12.8, 0, 0, 0, 1, "linear")]

    for i, letter in enumerate(WORD):
        frames = shifted(i)
        if i == 7:  # the Y that an I takes the place of
            frames = [(.5, 0, 0, 0, 1, MOVE), (.8, 0, -190, 0, 0, "linear"), (2.6, 0, -190, 0, 0, OUTC), (3.1, 0, 0, 0, 1, "linear")] + frames
        if i == 6:  # the L that goes missing
            frames = frames[:4] + [(10.5, 0, 0, 0, 1, MOVE), (10.8, 0, -190, 0, 0, "linear"), (12.7, 0, -190, 0, 0, OUTC), (13.2, 0, 0, 0, 1, "linear")]
        key(f"k{i}", letter, x0 + i * P, [(0, 0, 0, 0, 1, "linear")] + frames + [(LOOP, 0, 0, 0, 1, "linear")])

    def typo(name, letter, x, start, fall, dx, turn):
        lies = (dx, floor, turn)
        key(name, letter, x, [(0, 0, 70, 0, 0, "linear"), (start, 0, 70, 0, 0, OUTC), (start + .35, 0, 0, 0, 1, "linear"),
                              (fall - .5, 0, 0, 0, 1, "linear"), (fall - .35, 0, 0, -7, 1, "linear"), (fall - .2, 0, 0, 7, 1, "linear"),
                              (fall, 0, 0, 0, 1, FALL), (fall + .45, *lies, 1, "linear"), (14.2, *lies, 1, "linear"),
                              (14.7, dx, floor + 190, turn, 0, "linear"), (LOOP, dx, floor + 190, turn, 0, "linear")], typo=True, hidden=True)

    typo("ti", "I", x0 + 7 * P, .7, 2.4, 60, 90)
    typo("tl", "L", x0 + 6.5 * P, 5.75, 7.5, -90, -90)
    says = [("a wrong letter: replace it", .5, 5.2), ("one too many: leave it out", 5.6, 10.3), ("one missing: put it in", 10.6, 14.7)]
    for i, (s, a, z) in enumerate(says):
        css.append(f"@keyframes s{i}{{0%,{pct(a)}{{opacity:0}}{pct(a + .3)},{pct(z - .3)}{{opacity:1}}{pct(z)},to{{opacity:0}}}}")
        body.append(f'<g class="k" opacity="0" style="animation-name:s{i}">{text(s, W / 2, 76, 46, WHITE, "bold", "middle")[0]}</g>')
    svg("typocalypse.svg", W, H, "".join(css), "".join(body), "Typocalypse")


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, c in enumerate(a, 1):
        diagonal, row[0] = row[0], i
        for j, d in enumerate(b, 1):
            diagonal, row[j] = row[j], min(diagonal + (c != d), row[j] + 1, row[j - 1] + 1)
    return row[-1]


def demo():
    """The words, choices and limit of demo/src/main.rt."""
    source = (OUT.parent / "demo/src/main.rt").read_text()
    lists = [[w.replace('\\"', '"') for w in re.findall(r'"((?:\\.|[^"\\])*)"', re.search(rf"let {n} = \[(.*)\];", source)[1])]
             for n in ("choices", "words")]
    return *lists, int(re.search(r"report\(&words, &choices, (\d+)\)", source)[1])


def grid(theme):
    c = THEMES[theme]
    choices, words, limit = demo()
    W, ROW, TOP = 1280, 74, 176
    xs = [400 + 122 * i for i in range(len(choices) - 1)] + [1130]
    H = TOP + ROW * len(words) + 4
    t, w = text(f"closest, at most {limit} edits away", 48, 40, 44, c["ink"], "bold")
    body = [f'<rect x="2" y="8" width="34" height="34" rx="7" fill="{c["mark"]}"/>', t,
            text("number: edits between the two", W - 4, 40, 44, c["soft"], anchor="end")[0]]
    for x, choice in zip(xs, choices):
        body.append(text(choice, x, 136, 44, c["ink"], "bold", "middle")[0])
    for r, word in enumerate(words):
        y = TOP + r * ROW
        edits = [distance(word, choice) for choice in choices]
        best = edits.index(min(edits)) if min(edits) <= limit else None
        body.append(f'<rect y="{y - 13}" width="{W}" height="2" fill="{c["line"]}"/>')
        body.append(text(word or "(empty)", 4, y + 39, 44, c["ink"] if word else c["soft"])[0])
        for i, (x, n) in enumerate(zip(xs, edits)):
            if i == best:
                body.append(f'<rect x="{x - 38}" y="{y - 6}" width="76" height="60" rx="11" fill="{c["mark"]}"/>')
            body.append(text(str(n), x, y + 39, 44, c["on"] if i == best else c["soft"], "bold" if i == best else "regular", "middle")[0])
    svg(f"run-{theme}.svg", W, H, "", "".join(body), "The edits between each word and each choice of the example")


# The table "Break it": what is broken, and how many of the 4 tests fail.
BROKEN = [("A carriage return goes without quotes", 0), ("The last of two equally close words wins", 1), ("The row gets another choice than the closest", 1)]


def broken(theme):
    c = THEMES[theme]
    W, ROW, TOP, C = 1280, 88, 104, 36
    H = TOP + ROW * len(BROKEN)
    gate = W - 238
    body = [text("the 4 tests", gate - 40, 44, 44, c["soft"], anchor="end")[0], text("the prover", W - 4, 44, 44, c["soft"], anchor="end")[0]]
    for r, (name, fails) in enumerate(BROKEN):
        y = TOP + r * ROW
        body.append(f'<rect y="{y - 24}" width="{W}" height="2" fill="{c["line"]}"/>')
        body.append(text(name, 4, y + 34, 44, c["ink"])[0])
        for i in range(4):
            x = gate - 40 - (4 - i) * (C + 8) + 8
            if i < 4 - fails:
                body.append(f'<rect x="{x + 1.5}" y="{y + 1.5}" width="{C - 3}" height="{C - 3}" rx="6" fill="none" stroke="{c["soft"]}" stroke-width="3"/>'
                            f'<path d="M{x + 10} {y + 19}l6 6 11-13" fill="none" stroke="{c["soft"]}" stroke-width="3.5"/>')
            else:
                body.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" rx="7" fill="{c["mark"]}"/>'
                            f'<path d="M{x + 11} {y + 11}l14 14m0-14l-14 14" stroke="{c["on"]}" stroke-width="4"/>')
        t, w = text("refuses it", W - 16, y + 33, 44, c["on"], "bold", "end")
        body += [f'<rect x="{W - w - 32:.0f}" y="{y - 10}" width="{w + 32:.0f}" height="58" rx="11" fill="{c["mark"]}"/>', t]
    svg(f"broken-{theme}.svg", W, H, "", "".join(body), "Three broken versions, the tests and the prover")


def badge(name, left, right):
    H, pad, size = 30, 11, 17
    a, b = (text(s, 0, 0, size, INK, "bold")[1] for s in (left, right))
    w1, w2 = a + 2 * pad, b + 2 * pad
    body = (f'<rect width="{w1:.1f}" height="{H}" fill="{INK}"/><rect x="{w1:.1f}" width="{w2:.1f}" height="{H}" fill="{BLUE}"/>'
            f'<rect x="1" y="1" width="{w1 + w2 - 2:.1f}" height="{H - 2}" fill="none" stroke="{BLUE}" stroke-width="2"/>'
            + text(left, pad, 21, size, WHITE, "bold")[0] + text(right, w1 + pad, 21, size, WHITE, "bold")[0])
    (OUT / f"badge-{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w1 + w2:.1f}" height="{H}" role="img"><title>{left}: {right}</title>{body}</svg>\n')


banner()
for theme in THEMES:
    grid(theme)
    broken(theme)
badge("preview", "Checked with", "Rattle Foundation 0.1.0-preview.4")
badge("csv", "csv", "0.1.1")
badge("levenshtein", "levenshtein", "0.1.1")
