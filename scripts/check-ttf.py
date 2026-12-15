#!/usr/bin/env python3
"""Check that a TTF made by bdf2ttf.py matches its BDF pixel for pixel.

Fills every glyph outline at each pixel centre (nonzero winding, as TrueType
renderers do) and compares the result with the bitmap. Also checks advances and
the character map.

  check-ttf.py lime.bdf build/lime.ttf [--advance 5] [--ascent 8]
"""
import argparse
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

sys.dont_write_bytecode = True  # no __pycache__ in scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent))
from importlib import import_module  # noqa: E402

bdf2ttf = import_module("bdf2ttf")
PX = bdf2ttf.PX


def winding(contours, px, py):
    """Winding number of the point (px, py) for closed polygons."""
    w = 0
    for pts in contours:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if y0 <= py < y1 and (x1 - x0) * (py - y0) - (px - x0) * (y1 - y0) > 0:
                w += 1
            elif y1 <= py < y0 and (x1 - x0) * (py - y0) - (px - x0) * (y1 - y0) < 0:
                w -= 1
    return w


def rasterize(font, name):
    glyf = font["glyf"]
    g = glyf[name]
    if g.numberOfContours <= 0:
        return set()
    coords, ends, _ = g.getCoordinates(glyf)
    contours, start = [], 0
    for end in ends:
        contours.append([tuple(c) for c in coords[start:end + 1]])
        start = end + 1
    filled = set()
    for x in range(g.xMin // PX, g.xMax // PX):
        for y in range(g.yMin // PX, g.yMax // PX):
            if winding(contours, x * PX + PX // 2, y * PX + PX // 2) != 0:
                filled.add((x, y))
    return filled


def check(bdf, ttf, advance=None, ascent=None):
    props, src = bdf2ttf.read_bdf(bdf)
    font = TTFont(ttf)
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    ascent, descent = bdf2ttf.line_metrics(props, ascent)
    expected = bdf2ttf.select_chars(props, src, ascent, descent)
    problems = []
    if (font["hhea"].ascent, font["hhea"].descent) != (ascent * PX, -descent * PX):
        problems.append(f"line metrics {font['hhea'].ascent}/{font['hhea'].descent} "
                        f"!= {ascent * PX}/{-descent * PX}")
    for uni in bdf2ttf.DEC_GRAPHICS.values():  # line drawing from DEC slots stays inside the line
        if uni in src:  # the font has its own glyph (e.g. Latin-1 °), not a DEC one
            continue
        if uni in cmap and any(not -descent <= y < ascent for _, y in rasterize(font, cmap[uni])):
            problems.append(f"U+{uni:04X} {chr(uni)!r}: reaches outside the line")
    for code, g in sorted(expected.items()):
        name = cmap.get(code)
        if name is None:
            problems.append(f"U+{code:04X} missing from cmap")
            continue
        if rasterize(font, name) != g["pixels"]:
            problems.append(f"U+{code:04X} {chr(code)!r}: outline differs from bitmap")
        want = (advance or g["advance"]) * PX
        if hmtx[name][0] != want:
            problems.append(f"U+{code:04X}: advance {hmtx[name][0]} != {want}")
    return len(expected), problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("bdf")
    ap.add_argument("ttf")
    ap.add_argument("--advance", type=int)
    ap.add_argument("--ascent", type=int)
    args = ap.parse_args()
    count, problems = check(args.bdf, args.ttf, args.advance, args.ascent)
    status = "ok" if not problems else f"{len(problems)} PROBLEMS"
    print(f"{Path(args.ttf).name}: {count} glyphs, {status}")
    for p in problems[:20]:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
