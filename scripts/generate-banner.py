import os

from PIL import BdfFontFile, Image, ImageDraw, ImageFont


def font_loader(filename):
    """Load and cache the given BDF font on first access.
    """
    def loader_func(self):
        attrname = '_' + filename
        if not hasattr(self, attrname):
            with open(filename, 'rb') as fp:
                font = BdfFontFile.BdfFontFile(fp)
                imagefont = font.to_imagefont()
                setattr(self, attrname, imagefont)
                return imagefont

        return getattr(self, attrname)

    return property(loader_func)


class Fonts:
    anorexia_bold = font_loader('anorexia-bold.bdf')
    anorexia = font_loader('anorexia.bdf')
    aqui_bold = font_loader('aqui-bold.bdf')
    aqui = font_loader('aqui.bdf')
    cure_bold = font_loader('cure-bold.bdf')
    cure = font_loader('cure.bdf')
    drift_bold = font_loader('drift-bold.bdf')
    drift_unicode = font_loader('drift-unicode.bdf')
    drift = font_loader('drift.bdf')
    edges_bold = font_loader('edges-bold.bdf')
    edges = font_loader('edges.bdf')
    fkp = font_loader('fkp.bdf')
    gelly_bold = font_loader('gelly-bold.bdf')
    gelly = font_loader('gelly.bdf')
    glisp_bold = font_loader('glisp-bold.bdf')
    glisp = font_loader('glisp.bdf')
    kates_bold = font_loader('kates-bold.bdf')
    kates = font_loader('kates.bdf')
    lime_bold = font_loader('lime-bold.bdf')
    lime = font_loader('lime.bdf')
    mints_mild_bold = font_loader('mints-mild-bold.bdf')
    mints_mild = font_loader('mints-mild.bdf')
    mints_strong_bold = font_loader('mints-strong-bold.bdf')
    mints_strong = font_loader('mints-strong.bdf')
    nu_bold = font_loader('nu-bold.bdf')
    nu = font_loader('nu.bdf')
    smoothansi_bold = font_loader('smoothansi-bold.bdf')
    smoothansi = font_loader('smoothansi.bdf')
    snap_bold = font_loader('snap-bold.bdf')
    snap = font_loader('snap.bdf')


fonts = Fonts()


image = Image.new(mode='RGBA', size=(1214, 256), color='#ffffffff')
draw = ImageDraw.Draw(im=image)


def createTextImage(text, font, fill):
    """Create and return a new Image the size of the given text.
    """
    (left, top, right, bottom) = draw.textbbox(xy=(0, 0), text=text, font=font)

    layer = Image.new(mode='RGBA', size=(right, bottom), color='#ffffff00')

    layer_draw = ImageDraw.Draw(im=layer)
    layer_draw.text(xy=(0, 0), text=text, font=font, fill=fill)

    return layer


def scale(image, factor=1):
    """Scale the given image by a consistent factor, using NEAREST sampling.
    """
    return image.resize((image.width * factor, image.height * factor), resample=Image.Resampling.NEAREST)


image.alpha_composite(scale(createTextImage(text='artwiz-fonts-wl', font=fonts.snap_bold, fill='black'), 8), (340, 170))
image.alpha_composite(createTextImage(text='anorexia-bold', font=fonts.anorexia_bold, fill='#999'), (866, 114))
image.alpha_composite(createTextImage(text='anorexia', font=fonts.anorexia, fill='#999'), (123, 6))
image.alpha_composite(createTextImage(text='aqui-bold', font=fonts.aqui_bold, fill='#999'), (457, 95))
image.alpha_composite(createTextImage(text='aqui', font=fonts.aqui, fill='#999'), (1019, 108))
image.alpha_composite(createTextImage(text='cure-bold', font=fonts.cure_bold, fill='#999'), (907, 78))
image.alpha_composite(createTextImage(text='cure', font=fonts.cure, fill='#999'), (168, 79))
image.alpha_composite(createTextImage(text='drift-bold', font=fonts.drift_bold, fill='#999'), (80, 215))
#image.alpha_composite(createTextImage(text='drift-unicode', font=fonts.drift_unicode, fill='#999'), (1111, 184))
image.alpha_composite(createTextImage(text='drift', font=fonts.drift, fill='#999'), (374, 169))
image.alpha_composite(createTextImage(text='edges-bold', font=fonts.edges_bold, fill='#999'), (264, 45))
image.alpha_composite(createTextImage(text='edges', font=fonts.edges, fill='#999'), (763, 51))
image.alpha_composite(createTextImage(text='fkp', font=fonts.fkp, fill='#999'), (343, 68))
image.alpha_composite(createTextImage(text='gelly-bold', font=fonts.gelly_bold, fill='#999'), (804, 236))
image.alpha_composite(createTextImage(text='gelly', font=fonts.gelly, fill='#999'), (290, 109))
image.alpha_composite(createTextImage(text='glisp-bold', font=fonts.glisp_bold, fill='#999'), (643, 86))
image.alpha_composite(createTextImage(text='glisp', font=fonts.glisp, fill='#999'), (849, 175))
image.alpha_composite(createTextImage(text='kates-bold', font=fonts.kates_bold, fill='#999'), (139, 151))
image.alpha_composite(createTextImage(text='kates', font=fonts.kates, fill='#999'), (590, 106))
image.alpha_composite(createTextImage(text='lime-bold', font=fonts.lime_bold, fill='#999'), (1059, 162))
image.alpha_composite(createTextImage(text='lime', font=fonts.lime, fill='#999'), (309, 170))
image.alpha_composite(createTextImage(text='mints-mild-bold', font=fonts.mints_mild_bold, fill='#999'), (189, 136))
image.alpha_composite(createTextImage(text='mints-mild', font=fonts.mints_mild, fill='#999'), (791, 143))
image.alpha_composite(createTextImage(text='mints-strong-bold', font=fonts.mints_strong_bold, fill='#999'), (989, 49))
image.alpha_composite(createTextImage(text='mints-strong', font=fonts.mints_strong, fill='#999'), (103, 232))
image.alpha_composite(createTextImage(text='nu-bold', font=fonts.nu_bold, fill='#999'), (1122, 129))
image.alpha_composite(createTextImage(text='nu', font=fonts.nu, fill='#999'), (712, 23))
image.alpha_composite(createTextImage(text='smoothansi-bold', font=fonts.smoothansi_bold, fill='#999'), (938, 235))
image.alpha_composite(createTextImage(text='smoothansi', font=fonts.smoothansi, fill='#999'), (20, 91))
image.alpha_composite(createTextImage(text='snap-bold', font=fonts.snap_bold, fill='#999'), (470, 152))
image.alpha_composite(createTextImage(text='snap', font=fonts.snap, fill='#999'), (747, 104))

try:
    image.save('banner.png')
except OSError as ex:
    print("Error saving image:", ex)
