from __future__ import annotations

import os
from typing import BinaryIO

from sparse_list import SparseList

from PIL import FontFile, Image, ImageDraw, ImageFont
from PIL.BdfFontFile import bdf_char


class BdfFontFile(FontFile.FontFile):
    """Font file plugin for the X11 BDF format.

    This is a customized version to allow loading all glyphs, including Unicode ones.
    """

    def __init__(self, fp: BinaryIO) -> None:
        super().__init__()

        # Use a sparse list, so we can store all glyphs.
        self.glyph = SparseList([])

        s = fp.readline()
        if not s.startswith(b"STARTFONT 2.1"):
            msg = "not a valid BDF file"
            raise SyntaxError(msg)

        props = {}
        comments = []

        while True:
            s = fp.readline()
            if not s or s.startswith(b"ENDPROPERTIES"):
                break
            i = s.find(b" ")
            props[s[:i].decode("ascii")] = s[i + 1 : -1].decode("ascii")
            if s[:i] in [b"COMMENT", b"COPYRIGHT"]:
                if s.find(b"LogicalFontDescription") < 0:
                    comments.append(s[i + 1 : -1].decode("ascii"))

        while True:
            c = bdf_char(fp)
            if not c:
                break
            id, ch, (xy, dst, src), im = c
            # Don't check against len(self.glyph); we want all glyphs.
            if 0 <= ch:
                self.glyph[ch] = xy, dst, src, im


def generate_preview_image(filename):
    with open(filename, 'rb') as fp:
        bdf_font = BdfFontFile(fp)

    font = bdf_font.to_imagefont()

    background_color = '#1d262f'

    image = Image.new(mode='RGB', size=(1214, 1), color=background_color)
    draw = ImageDraw.Draw(im=image)

    (left, top, right, bottom) = draw.textbbox(xy=(0, 0), text=filename, font=font)
    line_height = bottom

    image = Image.new(mode='RGB', size=(image.width, line_height * 2 + 5), color=background_color)
    draw = ImageDraw.Draw(im=image)

    draw.text(xy=(0, 0), text=filename, font=font, fill='white')

    next_pos = (5, line_height * 2)
    last_char_width = 0
    for ch, glyph in enumerate(bdf_font.glyph):
        if glyph is None:
            continue

        xy, dst, src, im = glyph

        if (next_pos[0] + im.width + 1) > (image.width - 5):
            next_pos = (5, next_pos[1] + line_height + 1)

            old_image = image
            image = Image.new(mode='RGB', size=(image.width, next_pos[1] + 5), color=background_color)
            image.paste(old_image)
            old_image = None

        x_min, y_min, x_max, y_max = dst
        actual_pos = (
            next_pos[0] + x_min,
            next_pos[1] + y_min,
        )

        # Paste the glyph image from the font directly instead of using draw.text(), because font
        # objects returned by Image.core.font() don't support character ordinals above 255, and
        # we have fonts with Unicode characters.
        image.paste(im=im, box=actual_pos, mask=im)

        next_pos = (next_pos[0] + x_max + 1, next_pos[1])

    try:
        out_filename = f'previews/{filename}.png'
        print(f"Writing preview image to {out_filename} . . .")
        image.save(out_filename)
    except OSError as ex:
        print("Error saving image:", ex)


generate_preview_image('anorexia-bold.bdf')
generate_preview_image('anorexia.bdf')
generate_preview_image('aqui-bold.bdf')
generate_preview_image('aqui.bdf')
generate_preview_image('cure-bold.bdf')
generate_preview_image('cure.bdf')
generate_preview_image('drift-bold.bdf')
generate_preview_image('drift-unicode.bdf')
generate_preview_image('drift.bdf')
generate_preview_image('edges-bold.bdf')
generate_preview_image('edges.bdf')
generate_preview_image('fkp.bdf')
generate_preview_image('gelly-bold.bdf')
generate_preview_image('gelly.bdf')
generate_preview_image('glisp-bold.bdf')
generate_preview_image('glisp.bdf')
generate_preview_image('kates-bold.bdf')
generate_preview_image('kates.bdf')
generate_preview_image('lime-bold.bdf')
generate_preview_image('lime.bdf')
generate_preview_image('mints-mild-bold.bdf')
generate_preview_image('mints-mild.bdf')
generate_preview_image('mints-strong-bold.bdf')
generate_preview_image('mints-strong.bdf')
generate_preview_image('nu-bold.bdf')
generate_preview_image('nu.bdf')
generate_preview_image('smoothansi-bold.bdf')
generate_preview_image('smoothansi.bdf')
generate_preview_image('snap-bold.bdf')
generate_preview_image('snap.bdf')
