Description
-----------

A set of modified [artwiz fonts][] ([original site][]) based on [artwiz-aleczapka][] and [artwiz-latin1][], with:

 * Full [ISO/IEC 8859-1][] support (German, Portuguese, Swedish etc. characters; equivalent to the [Basic Latin][] and
    [Latin-1 Supplement][] blocks of [Unicode][])
 * Glyph names matching standard Unicode character names, 
 * A bold variant of each font. (based on artwiz-latin1's bold fonts, but with some fixes; most notably, font bounding
    box corrections)
 * Pixel-exact vector (TrueType) versions of every font, usable in modern GTK/Qt apps, browsers and terminals that no
    longer load bitmap fonts. See [Vector fonts](#vector-fonts).

[artwiz fonts]: https://web.archive.org/web/20201021124738/https://en.wikipedia.org/wiki/Artwiz_fonts
[original site]: https://web.archive.org/web/20011215030159/http://artwiz.artramp.org/index.phtml?section=files&browse=fonts
[artwiz-aleczapka]: http://artwizaleczapka.sourceforge.net/
[artwiz-latin1]: http://sourceforge.net/projects/artwiz-latin1/
[ISO/IEC 8859-1]: https://en.wikipedia.org/wiki/ISO_8859-1
[Basic Latin]:https://en.wikipedia.org/wiki/C0_Controls_and_Basic_Latin
[Latin-1 Supplement]: https://en.wikipedia.org/wiki/C1_Controls_and_Latin-1_Supplement
[Unicode]: https://en.wikipedia.org/wiki/Unicode


Prerequisites
-------------

For OTF output:
- [Fontforge](https://fontforge.org/en-US/)

For PCF (legacy) output:
- [bdftopcf](https://www.x.org/releases/X11R7.7/doc/man/man1/bdftopcf.1.xhtml)

For TTF (vector) output:
- Python 3 with [fontTools](https://github.com/fonttools/fonttools) (`python3-fonttools` on Debian/Ubuntu,
  `python-fonttools` on Arch)


Building
--------

Building is rather straightforward:

```bash
make
```

This will create a `build` directory, and create generated `.pcf`, `.otf` and `.ttf` files there.

You can opt to only generate one kind by running `make pcf`, `make otf` or `make ttf`.
`make check-ttf` verifies every `.ttf` against its `.bdf`, pixel for pixel.

If you wish to clean up the build output, you can run `make clean`.


Installation
------------

You have two options for installation: either installing the fonts system-wide (the default) or installing them in your home directory. (which doesn't require `root` access)

### System-wide installation

```bash
sudo make install
```

This will install the fonts to `/usr/share/fonts/artwiz-fonts-wl`, and create the Xorg config file
`/etc/X11/xorg.conf.d/40-x-fonts.conf` to enable them. It will also run `fc-cache` to update the system fontconfig cache.

You may specify values for the `DESTDIR`, `SYSCONFDIR`, `PREFIX`, `FONTDIR`, or `TARGET` variables after `make` in order to override the default paths.
(defaults: `DESTDIR=/`, `SYSCONFDIR=/etc`, `PREFIX=/usr`, `FONTDIR=$(PREFIX)/share/fonts`, `TARGET=$(FONTDIR)/artwiz-fonts-wl`)

You can also opt to only install one kind using `sudo make install-pcf`, `sudo make install-otf` or
`sudo make install-ttf`. The TTF install also adds `/etc/fonts/conf.d/75-artwiz-fonts-wl-vector.conf`
(see [Vector fonts](#vector-fonts)).


### Home directory installation

The OTF and TTF variants can be installed in your home directory.

```bash
make install-user
```

This will install the `.otf` and `.ttf` fonts into `~/.local/share/fonts/artwiz-fonts-wl/`, the vector fonts' fontconfig
rule into `~/.config/fontconfig/conf.d/`, and then regenerate the fontconfig cache for the current user.


### Vector fonts

`make ttf` converts every `.bdf` into a TrueType font named after the file, with `Vector` appended:
`lime.bdf` becomes **Lime Vector**, `mints-mild-bold.bdf` becomes **Mints Mild Vector Bold**, and so on. There is
also **Lime Narrow Vector**, which is lime at 5 px spacing (6 px for bold) instead of 7 px.

Both limes use a 10 px line (8 px above the baseline, 2 below), like the classic `lime.fon`, to fit more text in a
terminal. The BDF declares 11 px; only a dozen accented capitals (À É Ô and so on) and ¥ need the extra row, and they
overflow the line by 1 px.

Each pixel becomes a square in the outline, so the fonts look exactly like the bitmaps. For a perfectly crisp result,
use the font's pixel size or a multiple of it (lime: 10, 20, 30 px; kates: 14, 28 px). Other sizes still work and
just look slightly uneven, like a scaled screenshot. On a 96 DPI screen, 10 px is 7.5 pt.

The DEC line-drawing glyphs that X11 fonts keep in slots 0x01-0x1F (as used by xterm) are mapped to their Unicode
characters (`─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼ ◆ ▒` and others), so box drawing works in modern terminals. Some were drawn
taller than the line for X terminals, which clip each row; they are trimmed to the line so box lines meet row to row,
and the few that sit entirely outside it (such as `⎺`) are left out.

Hinting must stay off for the result to be pixel-exact: the outlines already sit on the pixel grid, and FreeType's
auto-hinter would move some accents up by a pixel. The fonts carry minimal TrueType programs so FreeType does not
auto-hint them, and `75-artwiz-fonts-wl-vector.conf` turns hinting off for these families (for "slight" hinting,
GNOME's default, which always auto-hints).

To convert one font by hand, e.g. with a different spacing:

```bash
python3 scripts/bdf2ttf.py --advance 6 --family "Snap Narrow Vector" snap.bdf snap-narrow.ttf
python3 scripts/check-ttf.py --advance 6 snap.bdf snap-narrow.ttf
```

`--ascent N` sets the line's height above the baseline in pixels, instead of the BDF's `FONT_ASCENT` (pass the
same option to `check-ttf.py`).


### Fontconfig configuration

If you use Ubuntu or another distro that disables bitmap fonts in fontconfig by default, you'll have to re-enable them:

```bash
rm /etc/fonts/conf.d/30-debconf-no-bitmaps.conf
```

On Arch Linux, this file is named `/etc/fonts/conf.d/70-no-bitmaps.conf`, and the file
`/etc/fonts/conf.avail/70-yes-bitmaps.conf` should be linked in its place:

```bash
rm /etc/fonts/conf.d/70-no-bitmaps.conf
ln -s /etc/fonts/conf.avail/70-yes-bitmaps.conf /etc/fonts/conf.d/
```


Testing Without Installation
----------------------------

Do the following:

 * Update the fontconfig cache:

		fc-cache -fv /PATH/TO/artwiz-fonts-wl

 * Create a new file `/etc/X11/xorg.conf.d/40-x-fonts.conf` with the contents:

		Section "Files"
			FontPath "/PATH/TO/artwiz-fonts-wl"
		EndSection


 * Add this to your fontconfig config file (eg. `/etc/fonts/local.conf`):

		<dir>/PATH/TO/artwiz-fonts-wl:unscaled</dir>


 * If you use Ubuntu or another distro that disables bitmap fonts in fontconfig by default:

		rm /etc/fonts/conf.d/30-debconf-no-bitmaps.conf

	On Arch Linux, this file is named `/etc/fonts/conf.d/70-no-bitmaps.conf`, and the file
	`/etc/fonts/conf.avail/70-yes-bitmaps.conf` should be linked in its place:

		rm /etc/fonts/conf.d/70-no-bitmaps.conf
		ln -s /etc/fonts/conf.avail/70-yes-bitmaps.conf /etc/fonts/conf.d/


 * Either restart X, or run:

		xset +fp /PATH/TO/artwiz-fonts-wl


 * Test it:

		xlsfonts | grep drift
		fc-list | grep drift


NOTE: Your installation may vary depending on your distro.


GTK Menus
---------

You might want to use these fonts in GTK 2.x apps menus and other widgets.
([screenshot](http://artwiz-latin1.sourceforge.net/screenshots/snap-gtk.png))

Originally sourced from (SourceForge)[https://sourceforge.net/projects/artwiz-latin1/]

Edit `~/.gtkrc.mine`, and add:

```
gtk-font-name = "snap 10"
```

and ensure that `~/.gtkrc-2.0` contains:

```
include "/home/your_home/.gtkrc.mine"
```

(`your_home` is just an example)


License
-------

artwiz-fonts-wl is released under the terms of [the GNU General Public License
(GPL) version 2](https://opensource.org/licenses/GPL-2.0).

The Artwiz fonts were originally released under the 
[ZIWTRA B00GIE LICENSE (ZBL)](LICENSE)

Archive.org original reference:
[ZIWTRA B00GIE LICENSE (ZBL)][ZBL].

[ZBL]: https://web.archive.org/web/20011214092005/http://artwiz.artramp.org/LICENSE
