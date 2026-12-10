.DEFAULT_GOAL := build

PYTHON ?= python3
PANDOC ?= pandoc
LATEXMK ?= latexmk
QPDF ?= qpdf
OPEN ?= xdg-open
IMAGE_TRANSCRIPTS ?= 0
PUBLISH_EBOOK ?= 1
BOOK_RELEASE ?= $(or $(firstword $(wildcard $(ROOT)/src/logos-demos/logos-demos/bin/book-release ../../logos-demos/bin/book-release)),logos-demos/bin/book-release)
BOOK_RELEASE_REPO ?= https://github.com/logos-demos/logos-demos.git
KDP_PAPER ?= premium-color
KDP_DIR := ../pub/kdp
KDP_INTERIOR := $(KDP_DIR)/sudocode-interior-vectorized.pdf
KDP_SOURCE := build/short/sudocode-kdp.pdf
COVER_OUTPUT ?= build/sudocode-cover-vectorized.pdf
COVER_INPUT := $(or $(COVER_INTERIOR),$(firstword $(wildcard $(KDP_INTERIOR) $(KDP_SOURCE))),$(KDP_SOURCE))
MARKDOWN := markdown+hard_line_breaks-implicit_figures-yaml_metadata_block-raw_tex-simple_tables-multiline_tables-grid_tables-blank_before_header
TRANSCRIPTS := $(if $(filter 1,$(IMAGE_TRANSCRIPTS)),--image-transcripts)

.PHONY: build build-pdf short short-pdf kdp-interior manuscript short-manuscript story-tex short-story-tex open publish publish-kdp cover ebook clean help

build: build-pdf
	$(OPEN) sudocode.pdf

short: short-pdf
	$(OPEN) sudocode-short.pdf

build-pdf: story-tex
short-pdf kdp-interior: short-story-tex
build-pdf: book := sudocode
build-pdf: output := build
short-pdf kdp-interior: output := build/short
build-pdf short-pdf: reading-pdf = $(book).pdf
short-pdf: book := sudocode-short
kdp-interior: book := sudocode-kdp
kdp-interior: print-options := \def\SudocodePrint{}
short-pdf kdp-interior: tex-options = -usepretex='\def\SudocodeBuildDir{$(output)}$(print-options)'

manuscript: output := build
short-manuscript: output := build/short
short-manuscript: edition := --short
manuscript short-manuscript:
	$(PYTHON) assemble.py --build-dir "$(output)" $(edition) $(TRANSCRIPTS)

story-tex: manuscript
short-story-tex: short-manuscript
story-tex: output := build
short-story-tex: output := build/short
story-tex short-story-tex:
	$(PANDOC) --from="$(MARKDOWN)" \
		--to=latex --top-level-division=chapter --no-highlight --lua-filter=voices.lua --lua-filter=navigation.lua \
		--output="$(output)/story.tex.tmp" "$(output)/story.md"
	@if cmp -s "$(output)/story.tex.tmp" "$(output)/story.tex"; then rm "$(output)/story.tex.tmp"; else mv "$(output)/story.tex.tmp" "$(output)/story.tex"; fi

build-pdf short-pdf kdp-interior:
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error -outdir="$(output)/latex" -jobname="$(book)" $(tex-options) master.tex
	@if [ ! -s "$(output)/$(book).pdf" ] || [ "$(output)/latex/$(book).pdf" -nt "$(output)/$(book).pdf" ]; then \
		$(QPDF) --check "$(output)/latex/$(book).pdf" && \
		cp "$(output)/latex/$(book).pdf" "$(output)/$(book).pdf.tmp" && \
		mv "$(output)/$(book).pdf.tmp" "$(output)/$(book).pdf"; \
	fi
	@if [ -n "$(reading-pdf)" ] && { [ ! -s "$(reading-pdf)" ] || [ "$(output)/$(book).pdf" -nt "$(reading-pdf)" ]; }; then \
		cp "$(output)/$(book).pdf" "$(reading-pdf).tmp" && \
		mv "$(reading-pdf).tmp" "$(reading-pdf)"; \
	fi

open: build

logos-demos/bin/book-release:
	@if test -d logos-demos; then \
		git -C logos-demos pull --ff-only; \
	else \
		git clone --depth 1 --branch master -- "$(BOOK_RELEASE_REPO)" logos-demos; \
	fi
	@test -x "$@"

define release-ebook
"$(BOOK_RELEASE)" ebook "$(1)/story.md" "$(2)" --from="$(MARKDOWN)" \
	--resource-path="$(1)" --lua-filter=epub.lua --metadata=title:Sudocode "--metadata=subtitle:The Book of Roots" \
	--metadata=lang:en --metadata=identifier:https://github.com/logos-demos/sudocode
endef

ebook: manuscript $(BOOK_RELEASE)
	$(call release-ebook,build,../runtime/sudocode.epub)

cover: $(if $(or $(COVER_INTERIOR),$(wildcard $(COVER_INPUT))),,kdp-interior)
	$(PYTHON) kdp_cover.py "$(COVER_INPUT)" "$(COVER_OUTPUT)" --paper "$(KDP_PAPER)"

publish-kdp: $(if $(COVER_INTERIOR),,kdp-interior $(BOOK_RELEASE))
	@set -eu; \
	mkdir -p "$(KDP_DIR)"; \
	stage=$$(mktemp -d "$(KDP_DIR)/.publish.XXXXXX"); \
	trap 'rm -r -- "$$stage"' EXIT; \
	interior="$$stage/sudocode-interior-vectorized.pdf"; \
	if [ -n "$(COVER_INTERIOR)" ]; then \
		cp -- "$(COVER_INTERIOR)" "$$interior"; \
		$(QPDF) --check "$$interior"; \
		fonts=$$(pdffonts "$$interior"); \
		if [ -n "$$(printf '%s\n' "$$fonts" | tail -n +3)" ]; then \
			printf '%s\n' 'COVER_INTERIOR must be an outlined PDF for publish-kdp.' >&2; exit 1; \
		fi; \
	else \
		"$(BOOK_RELEASE)" vectorize "$(KDP_SOURCE)" "$$interior"; \
	fi; \
	$(PYTHON) kdp_cover.py "$$interior" "$$stage/sudocode-cover-vectorized.pdf" --paper "$(KDP_PAPER)"; \
	( flock 9; mv -f -- "$$stage"/*.pdf "$(KDP_DIR)/" ) 9>"$(KDP_DIR)/.publish.lock"

publish: build-pdf $(BOOK_RELEASE) publish-kdp
	@set -eu; \
	mkdir -p ../runtime; \
	stage=$$(mktemp -d ../runtime/.publish.XXXXXX); \
	trap 'rm -r -- "$$stage"' EXIT; \
	"$(BOOK_RELEASE)" vectorize sudocode.pdf "$$stage/sudocode-vectorized.pdf"; \
	if [ "$(PUBLISH_EBOOK)" = 1 ]; then \
		$(call release-ebook,build,$$stage/sudocode.epub); \
	fi; \
	( flock 9; mv -f -- "$$stage"/* ../runtime/ ) 9>../runtime/.publish.lock

clean:
	rm -rf build

help:
	@printf '%s\n' 'make [build | open | short | publish | publish-kdp | cover | ebook | clean | install | develop | uninstall]'
	@printf '%s\n' 'make publish-kdp  (prepare the short-edition paperback PDFs in pub/kdp/)' \
		'make cover COVER_INTERIOR=path/to/interior.pdf  (render the wrap in src/build/)'
	@printf '%s\n' 'make IMAGE_TRANSCRIPTS=1  (show draft OCR/ASCII alongside images)'

-include dictionary.mk
