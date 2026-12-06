.DEFAULT_GOAL := build

PYTHON ?= python3
PANDOC ?= pandoc
LATEXMK ?= latexmk
QPDF ?= qpdf
OPEN ?= xdg-open
IMAGE_TRANSCRIPTS ?= 0

.PHONY: build build-pdf open clean help

build: build-pdf
	$(OPEN) sudocode.pdf

build-pdf:
	$(PYTHON) assemble.py $(if $(filter 1,$(IMAGE_TRANSCRIPTS)),--image-transcripts)
	$(PANDOC) --from=markdown+hard_line_breaks-implicit_figures-yaml_metadata_block-raw_tex-simple_tables-multiline_tables-grid_tables-blank_before_header \
		--to=latex --top-level-division=chapter --no-highlight --lua-filter=voices.lua --lua-filter=navigation.lua \
		--output=build/story.tex.tmp build/story.md
	@if cmp -s build/story.tex.tmp build/story.tex; then rm build/story.tex.tmp; else mv build/story.tex.tmp build/story.tex; fi
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error -outdir=build/latex -jobname=sudocode master.tex
	@if [ ! -s build/sudocode.pdf ] || [ build/latex/sudocode.pdf -nt build/sudocode.pdf ]; then \
		$(QPDF) --check build/latex/sudocode.pdf && \
		cp build/latex/sudocode.pdf build/sudocode.pdf.tmp && \
		mv build/sudocode.pdf.tmp build/sudocode.pdf; \
	fi
	@if [ ! -s sudocode.pdf ] || [ build/sudocode.pdf -nt sudocode.pdf ]; then \
		cp build/sudocode.pdf sudocode.pdf.tmp && \
		mv sudocode.pdf.tmp sudocode.pdf; \
	fi

open: build

clean:
	rm -rf build

help:
	@printf '%s\n' 'make [build | open | clean | install | develop | uninstall]'
	@printf '%s\n' 'make IMAGE_TRANSCRIPTS=1  (show draft OCR/ASCII alongside images)'

-include dictionary.mk
