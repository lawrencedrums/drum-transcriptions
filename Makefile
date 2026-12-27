LILYPOND ?= lilypond

CHARTS := $(wildcard charts/*.ly)
PDFS   := $(patsubst charts/%.ly,pdf/%.pdf,$(CHARTS))

.PHONY: all clean

all: $(PDFS)

pdf/%.pdf: charts/%.ly | pdf
	$(LILYPOND) --loglevel=WARN -o pdf/$* $<

pdf:
	mkdir -p pdf

clean:
	rm -rf pdf
