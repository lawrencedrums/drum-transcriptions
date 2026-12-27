LILYPOND ?= lilypond

CHARTS := $(wildcard charts/*.ly)
PDFS   := $(patsubst charts/%.ly,pdf/%.pdf,$(CHARTS))

.PHONY: all clean annotate

all: $(PDFS)

pdf/%.pdf: charts/%.ly | pdf
	$(LILYPOND) --loglevel=WARN -o pdf/$* $<

pdf:
	mkdir -p pdf

clean:
	rm -rf pdf

# Prototype: open Frescobaldi with the Annotate extension (frescobaldi/annotate).
# Sets Frescobaldi's extensions folder; quit Frescobaldi first.
annotate:
	@! pgrep -xq Frescobaldi || { echo "Quit Frescobaldi first."; exit 1; }
	defaults write org.frescobaldi.frescobaldi extension-settings.root-directory "$(CURDIR)/frescobaldi"
	open -a Frescobaldi $(CHARTS)
