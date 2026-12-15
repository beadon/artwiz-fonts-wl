#!/usr/bin/env python3
"""Convert a BDF bitmap font into a pixel-exact TrueType (vector) font.

Every pixel becomes a square of 100 font units and adjacent pixels are merged into
clean outlines, so the font looks exactly like the bitmap. The em is PIXEL_SIZE
pixels, so a font with PIXEL_SIZE 10 renders pixel-exact at 10, 20, 30 ... px
(with hinting off; see --fontconfig).

  bdf2ttf.py lime.bdf build/lime.ttf
  bdf2ttf.py --advance 5 --ascent 8 --family "Lime Narrow Vector" lime.bdf build/lime-narrow.ttf
  bdf2ttf.py --fontconfig build/75-artwiz-fonts-wl-vector.conf build/*.ttf

Requires fontTools (python3-fonttools).
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram

PX = 100  # font units per pixel

# X11 ISO8859 fonts keep the DEC VT100 special graphics in slots 0x01-0x1F.
# Map them to their Unicode characters (ones already present elsewhere are skipped).
DEC_GRAPHICS = {
    0x01: 0x25C6, 0x02: 0x2592, 0x03: 0x2409, 0x04: 0x240C, 0x05: 0x240D, 0x06: 0x240A,
    0x07: 0x00B0, 0x08: 0x00B1, 0x09: 0x2424, 0x0A: 0x240B, 0x0B: 0x2518, 0x0C: 0x2510,
    0x0D: 0x250C, 0x0E: 0x2514, 0x0F: 0x253C, 0x10: 0x23BA, 0x11: 0x23BB, 0x12: 0x2500,
    0x13: 0x23BC, 0x14: 0x23BD, 0x15: 0x251C, 0x16: 0x2524, 0x17: 0x2534, 0x18: 0x252C,
    0x19: 0x2502, 0x1A: 0x2264, 0x1B: 0x2265, 0x1C: 0x03C0, 0x1D: 0x2260, 0x1E: 0x00A3,
    0x1F: 0x00B7,
}


def read_bdf(path):
    """Return (properties, glyphs). Glyph pixels are (x, y), y counted up from the
    baseline (0 = the row just above it)."""
    props, glyphs = {}, {}
    lines = Path(path).read_text(encoding="latin-1").splitlines()
    i, in_props, glyph = 0, False, None
    while i < len(lines):
        line = lines[i]
        key, _, rest = line.partition(" ")
        if key == "STARTPROPERTIES":
            in_props = True
        elif key == "ENDPROPERTIES":
            in_props = False
        elif in_props:
            props[key] = rest.strip().strip('"')
        elif key == "STARTCHAR":
            glyph = {"name": rest.strip()}
        elif key == "ENCODING":
            glyph["code"] = int(rest.split()[0])
        elif key == "DWIDTH":
            glyph["advance"] = int(rest.split()[0])
        elif key == "BBX":
            glyph["bbx"] = tuple(map(int, rest.split()))
        elif key == "BITMAP":
            bw, bh, bx, by = glyph["bbx"]
            pixels = set()
            for r in range(bh):
                row = lines[i + 1 + r].strip()
                bits, nbits = int(row, 16), len(row) * 4
                for c in range(bw):
                    if (bits >> (nbits - 1 - c)) & 1:
                        pixels.add((bx + c, by + bh - 1 - r))
            glyph["pixels"] = pixels
            i += bh
        elif key == "ENDCHAR":
            if glyph.get("code", -1) >= 0:
                glyphs[glyph["code"]] = glyph
            glyph = None
        i += 1
    return props, glyphs


def outline(pixels):
    """Merge pixels into closed contours: outer edges clockwise, holes counter-clockwise."""
    edges = defaultdict(list)
    for x, y in pixels:
        corners = [(x, y + 1), (x + 1, y + 1), (x + 1, y), (x, y)]  # clockwise
        for a, b in zip(corners, corners[1:] + corners[:1]):
            if a in edges[b]:      # shared with a neighbouring pixel: the edges cancel
                edges[b].remove(a)
            else:
                edges[a].append(b)
    contours = []
    while True:
        start = next((k for k, v in edges.items() if v), None)
        if start is None:
            return contours
        contour, cur, heading = [start], start, None
        while True:
            outs = edges[cur]
            if len(outs) > 1 and heading:
                # Pixels touching diagonally: turn left, so both pixels end up in one
                # contour. As separate squares meeting at a corner, FreeType's hinting
                # snaps the upper one (an accent, typically) a pixel too high.
                outs.sort(key=lambda n: heading[1] * (n[0] - cur[0]) - heading[0] * (n[1] - cur[1]))
            nxt = outs.pop(0)
            heading = (nxt[0] - cur[0], nxt[1] - cur[1])
            cur = nxt
            if cur == start and not edges[start]:
                break
            contour.append(cur)
        n = len(contour)
        contours.append([p for k, p in enumerate(contour)  # drop mid-run points
                         if (p[0] - contour[k - 1][0]) * (contour[(k + 1) % n][1] - p[1])
                         != (p[1] - contour[k - 1][1]) * (contour[(k + 1) % n][0] - p[0])])


def draw(pixels):
    pen = TTGlyphPen(None)
    for contour in outline(pixels):
        pen.moveTo((contour[0][0] * PX, contour[0][1] * PX))
        for x, y in contour[1:]:
            pen.lineTo((x * PX, y * PX))
        pen.closePath()
    return pen.glyph()


def family_name(bdf):
    """mints-mild-bold.bdf -> "Mints Mild Vector" (the file name, not FAMILY_NAME, which
    is not unique: drift.bdf and drift-unicode.bdf are both "drift")."""
    stem = Path(bdf).stem
    stem = stem[:-len("-bold")] if stem.endswith("-bold") else stem
    return f"{stem.replace('-', ' ').title()} Vector"


def line_metrics(props, ascent=None):
    """(ascent, descent) in pixels: the BDF's, or the given ascent instead."""
    return (ascent if ascent is not None else int(props["FONT_ASCENT"])), int(props["FONT_DESCENT"])


def select_chars(props, src, ascent, descent):
    """Unicode code point -> glyph for every character the TTF will contain."""
    chars = {}
    for code, g in src.items():
        if code >= 32 and not 0x7F <= code < 0xA0:
            chars[code] = g
    if props.get("CHARSET_REGISTRY", "").upper() != "ISO10646":
        for slot, uni in DEC_GRAPHICS.items():
            if slot not in src or uni in chars:
                continue
            # These were drawn for X terminals that clip each row, and some reach well
            # above the line. Trim them to the line so box lines meet row to row.
            pixels = {(x, y) for x, y in src[slot]["pixels"] if -descent <= y < ascent}
            if pixels:
                chars[uni] = dict(src[slot], pixels=pixels)
    if 0xA0 not in chars and 0x20 in chars:
        chars[0xA0] = chars[0x20]
    return chars


def build(bdf, out, family=None, advance=None, ascent=None):
    props, src = read_bdf(bdf)
    pixel_size = int(props.get("PIXEL_SIZE", 10))
    ascent, descent = line_metrics(props, ascent)
    bold = props.get("WEIGHT_NAME", "").lower() == "bold"
    family = family or family_name(bdf)
    style = "Bold" if bold else "Regular"
    chars = select_chars(props, src, ascent, descent)

    advances = {c: (advance or g["advance"]) for c, g in chars.items()}
    monospace = len(set(advances.values())) == 1
    names = {c: f"uni{c:04X}" if c < 0x10000 else f"u{c:05X}" for c in chars}
    notdef_w = max(advances.values())
    box = {(x, y) for x in range(1, notdef_w - 1) for y in range(0, ascent - 1)}
    inner = {(x, y) for x in range(2, notdef_w - 2) for y in range(1, ascent - 2)}
    glyphs = {".notdef": draw(box - inner)}
    glyphs.update({names[c]: draw(g["pixels"]) for c, g in chars.items()})
    metrics = {".notdef": (notdef_w * PX, PX)}
    for c, g in chars.items():
        xs = [x for x, _ in g["pixels"]]
        metrics[names[c]] = (advances[c] * PX, min(xs) * PX if xs else 0)

    top = max([y for g in chars.values() for _, y in g["pixels"]] + [ascent - 1]) + 1
    bottom = min([y for g in chars.values() for _, y in g["pixels"]] + [-descent])
    x_height = max((y for _, y in chars.get(0x78, {"pixels": set()})["pixels"]), default=ascent // 2) + 1
    cap_height = max((y for _, y in chars.get(0x48, {"pixels": set()})["pixels"]), default=ascent - 2) + 1
    ps_family = family.replace(" ", "")

    fb = FontBuilder(unitsPerEm=pixel_size * PX, isTTF=True)
    fb.setupGlyphOrder([".notdef"] + [names[c] for c in sorted(chars)])
    fb.setupCharacterMap({c: names[c] for c in chars})
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ascent * PX, descent=-descent * PX, lineGap=0)
    fb.setupNameTable({
        "familyName": family,
        "styleName": style,
        "uniqueFontIdentifier": f"artwiz-fonts-wl:{ps_family}-{style}",
        "fullName": f"{family} {style}",
        "psName": f"{ps_family}-{style}",
        "version": f"Version {Path(__file__).resolve().parent.parent.joinpath('VERSION').read_text().strip()}",
        "copyright": props.get("COPYRIGHT", "artwiz"),
        "description": f"Pixel-exact vector conversion of {Path(bdf).name} from artwiz-fonts-wl",
        "licenseDescription": "GNU General Public License version 2",
        "licenseInfoURL": "https://opensource.org/licenses/GPL-2.0",
    })
    fb.setupOS2(
        version=4, achVendID="NONE",
        usWeightClass=700 if bold else 400,
        fsSelection=(0x20 if bold else 0x40) | 0x80,  # BOLD or REGULAR, USE_TYPO_METRICS
        sTypoAscender=ascent * PX, sTypoDescender=-descent * PX, sTypoLineGap=0,
        usWinAscent=top * PX, usWinDescent=-bottom * PX,
        xAvgCharWidth=round(sum(advances.values()) / len(advances) * PX),
        sxHeight=x_height * PX, sCapHeight=cap_height * PX,
        panose=dict(bFamilyType=2, bSerifStyle=0, bWeight=8 if bold else 5,
                    bProportion=9 if monospace else 0, bContrast=0, bStrokeVariation=0,
                    bArmStyle=0, bLetterForm=0, bMidline=0, bXHeight=0),
    )
    fb.setupPost(isFixedPitch=int(monospace), underlinePosition=-PX, underlineThickness=PX)
    fb.font["head"].macStyle = 1 if bold else 0
    # FreeType treats a TrueType font without an fpgm table as unhinted and runs its
    # auto-hinter, which nudges accents a pixel off the grid. Minimal font and control
    # programs select the native TrueType hinter instead, which leaves these
    # already-on-grid outlines alone. (Light hinting always uses the auto-hinter; the
    # fontconfig rule from --fontconfig covers that.)
    for tag in ("fpgm", "prep"):
        table = newTable(tag)
        table.program = ttProgram.Program()
        table.program.fromAssembly(["SVTCA[0]"])  # set vectors to the y axis: moves nothing
        fb.font[tag] = table
    fb.save(out)


def write_fontconfig(out, ttfs):
    """fontconfig rule turning hinting off for the given fonts: their outlines already sit
    on the pixel grid, and FreeType's hinting would only move pixels (accents, mostly)."""
    families = sorted({TTFont(f)["name"].getDebugName(1) for f in ttfs})
    # One <match> per family: fontconfig ignores a <test> that lists several values.
    matches = "".join(f"""  <match target="font">
    <test name="family" compare="eq"><string>{family}</string></test>
    <edit name="hinting" mode="assign"><bool>false</bool></edit>
    <edit name="autohint" mode="assign"><bool>false</bool></edit>
    <edit name="hintstyle" mode="assign"><const>hintnone</const></edit>
  </match>
""" for family in families)
    Path(out).write_text(f"""<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<!-- artwiz-fonts-wl vector fonts: outlines sit exactly on the pixel grid, so turn
     hinting off; otherwise FreeType moves some pixels (mostly accents) by one. -->
<fontconfig>
{matches}</fontconfig>
""")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--family", help='family name (default: from the file name, e.g. "Lime Vector")')
    ap.add_argument("--advance", type=int, help="force every glyph to this advance width, in pixels")
    ap.add_argument("--ascent", type=int, help="line ascent in pixels instead of FONT_ASCENT "
                    "(taller glyphs keep their shape and overflow the line)")
    ap.add_argument("--fontconfig", metavar="CONF", help="write a fontconfig rule for the given .ttf files")
    ap.add_argument("files", nargs="+")
    args = ap.parse_args()
    if args.fontconfig:
        write_fontconfig(args.fontconfig, args.files)
    elif len(args.files) == 2:
        build(args.files[0], args.files[1], args.family, args.advance, args.ascent)
    else:
        ap.error("give one BDF and one output .ttf")


if __name__ == "__main__":
    sys.exit(main())
