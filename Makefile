OUTDIR ?= ./build

DESTDIR ?= /
SYSCONFDIR ?= /etc
XORGCONFDIR ?= $(SYSCONFDIR)/X11/xorg.conf.d
PREFIX ?= /usr
FONTDIR ?= $(PREFIX)/share/fonts
TARGET ?= $(FONTDIR)/artwiz-fonts-wl
USER_FONTDIR ?= $(HOME)/.local/share/fonts
USER_TARGET ?= $(USER_FONTDIR)/artwiz-fonts-wl

BDFTOPCF ?= bdftopcf
BDFTOPCF_TERMINAL_FONT = -t

FONTFORGE ?= fontforge

PYTHON ?= python3
BDF2TTF = $(PYTHON) scripts/bdf2ttf.py
CHECKTTF = $(PYTHON) scripts/check-ttf.py
FONTCONFIG_CONFDIR ?= $(SYSCONFDIR)/fonts/conf.d
USER_FONTCONFIG_CONFDIR ?= $(or $(XDG_CONFIG_HOME),$(HOME)/.config)/fontconfig/conf.d
TTF_FONTCONFIG = 75-artwiz-fonts-wl-vector.conf

monospace = aqui drift edges fkp kates lime smoothansi
monospace := $(monospace:%=%.bdf) $(monospace:%=%-bold.bdf)


VPATH = ..
#vpath %.bdf ..

pcf_font_outputs := $(patsubst %.bdf,$(OUTDIR)/%.pcf,$(wildcard *.bdf))
pcf_fontdir_outputs := fonts.alias fonts.dir fonts.scale
pcf_fontdir_outputs := $(patsubst %,$(OUTDIR)/%,$(pcf_fontdir_outputs))
pcf_outputs := $(pcf_font_outputs) $(pcf_fontdir_outputs) $(OUTDIR)/x11-artwiz-fonts-wl.conf

otf_font_outputs := $(patsubst %.bdf,$(OUTDIR)/%.otf,$(filter-out %-bold.bdf,$(wildcard *.bdf)))
otf_fontdir_outputs := fonts.alias fonts.dir fonts.scale
otf_fontdir_outputs := $(patsubst %,$(OUTDIR)/%,$(otf_fontdir_outputs))
otf_outputs := $(otf_font_outputs) $(otf_fontdir_outputs)

# Pixel-exact vector fonts. lime-narrow is lime at 5 px spacing (6 px for bold).
# Both limes use a 10 px line (8 + 2), like the classic lime.fon; the BDF declares
# 11 px, which only a few accented capitals need (they overflow by 1 px).
LIME_TTF_FLAGS = --ascent 8
narrow_ttf_outputs := $(OUTDIR)/lime-narrow.ttf $(OUTDIR)/lime-narrow-bold.ttf
ttf_font_outputs := $(patsubst %.bdf,$(OUTDIR)/%.ttf,$(wildcard *.bdf)) $(narrow_ttf_outputs)
ttf_outputs := $(ttf_font_outputs) $(OUTDIR)/$(TTF_FONTCONFIG)


.PHONY: all pcf otf ttf check-ttf clean distclean install-pcf install-otf install-ttf install-ttf-user

all: pcf otf ttf
pcf: $(pcf_outputs)
otf: $(otf_outputs)
ttf: $(ttf_outputs)

clean:
	rm -f $(pcf_outputs) $(otf_outputs) $(ttf_outputs)

distclean:
	rm -r $(OUTDIR)


install: install-pcf install-otf install-ttf build-fontconfig-system-cache

install-user: install-otf-user install-ttf-user build-fontconfig-user-cache

install-pcf: $(pcf_outputs)
	install -m755 -d $(DESTDIR)/$(XORGCONFDIR)
	install -m644 $(OUTDIR)/x11-artwiz-fonts-wl.conf $(DESTDIR)/$(XORGCONFDIR)/40-artwiz-fonts-wl.conf
	install -m755 -d $(DESTDIR)/$(TARGET)
	install -m644 -t $(DESTDIR)/$(TARGET) $(pcf_font_outputs) $(pcf_fontdir_outputs)

install-otf: $(otf_outputs)
	install -m755 -d $(DESTDIR)/$(TARGET)
	install -m644 -t $(DESTDIR)/$(TARGET) $(otf_font_outputs) $(otf_fontdir_outputs)

install-otf-user: $(otf_outputs)
	install -m755 -d $(USER_TARGET)
	install -m644 -t $(USER_TARGET) $(otf_font_outputs) $(otf_fontdir_outputs)

install-ttf: $(ttf_outputs)
	install -m755 -d $(DESTDIR)/$(TARGET) $(DESTDIR)/$(FONTCONFIG_CONFDIR)
	install -m644 -t $(DESTDIR)/$(TARGET) $(ttf_font_outputs)
	install -m644 $(OUTDIR)/$(TTF_FONTCONFIG) $(DESTDIR)/$(FONTCONFIG_CONFDIR)/$(TTF_FONTCONFIG)

install-ttf-user: $(ttf_outputs)
	install -m755 -d $(USER_TARGET) $(USER_FONTCONFIG_CONFDIR)
	install -m644 -t $(USER_TARGET) $(ttf_font_outputs)
	install -m644 $(OUTDIR)/$(TTF_FONTCONFIG) $(USER_FONTCONFIG_CONFDIR)/$(TTF_FONTCONFIG)

check-ttf: $(ttf_font_outputs)
	@status=0; \
	for bdf in *.bdf; do \
		case $$bdf in lime.bdf|lime-bold.bdf) flags="$(LIME_TTF_FLAGS)";; *) flags=;; esac; \
		$(CHECKTTF) $$flags $$bdf $(OUTDIR)/$${bdf%.bdf}.ttf || status=1; \
	done; \
	$(CHECKTTF) $(LIME_TTF_FLAGS) --advance 5 lime.bdf $(OUTDIR)/lime-narrow.ttf || status=1; \
	$(CHECKTTF) $(LIME_TTF_FLAGS) --advance 6 lime-bold.bdf $(OUTDIR)/lime-narrow-bold.ttf || status=1; \
	exit $$status

build-fontconfig-user-cache:
	fc-cache -f

build-fontconfig-system-cache:
	fc-cache -fs


$(OUTDIR)/fonts.alias: fonts.alias
	cp $< $@

$(OUTDIR)/fonts.scale: $(OUTDIR)/fonts.alias
	mkfontscale $(OUTDIR)

$(OUTDIR)/fonts.dir: $(OUTDIR)/fonts.alias $(OUTDIR)/fonts.scale
	mkfontdir $(OUTDIR)

$(OUTDIR)/x11-artwiz-fonts-wl.conf: templates/x11-artwiz-fonts-wl.conf
	sed 's@%(TARGET)@'$(TARGET)'@g' $< > $@

$(OUTDIR):
	mkdir -p $@

$(OUTDIR)/%.pcf: %.bdf $(OUTDIR)
	$(BDFTOPCF) $(if $(findstring $(notdir $<),$(monospace)),$(BDFTOPCF_TERMINAL_FONT)) -o $@ $<

$(OUTDIR)/%.otf: %.bdf $(OUTDIR)
	$(FONTFORGE) -script scripts/fontforge-convert.pe $< $@

$(OUTDIR)/lime.ttf $(OUTDIR)/lime-bold.ttf: TTF_FLAGS = $(LIME_TTF_FLAGS)

$(OUTDIR)/%.ttf: %.bdf scripts/bdf2ttf.py VERSION | $(OUTDIR)
	$(BDF2TTF) $(TTF_FLAGS) $< $@

$(OUTDIR)/lime-narrow.ttf: lime.bdf scripts/bdf2ttf.py VERSION | $(OUTDIR)
	$(BDF2TTF) $(LIME_TTF_FLAGS) --advance 5 --family "Lime Narrow Vector" $< $@

$(OUTDIR)/lime-narrow-bold.ttf: lime-bold.bdf scripts/bdf2ttf.py VERSION | $(OUTDIR)
	$(BDF2TTF) $(LIME_TTF_FLAGS) --advance 6 --family "Lime Narrow Vector" $< $@

$(OUTDIR)/$(TTF_FONTCONFIG): $(ttf_font_outputs) scripts/bdf2ttf.py
	$(BDF2TTF) --fontconfig $@ $(ttf_font_outputs)
