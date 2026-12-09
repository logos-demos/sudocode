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
MARKDOWN := markdown+hard_line_breaks-implicit_figures-yaml_metadata_block-raw_tex-simple_tables-multiline_tables-grid_tables-blank_before_header
TRANSCRIPTS := $(if $(filter 1,$(IMAGE_TRANSCRIPTS)),--image-transcripts)

.PHONY: build build-pdf short short-pdf manuscript short-manuscript open publish ebook clean help

build: build-pdf
	$(OPEN) sudocode.pdf

short: short-pdf
	$(OPEN) sudocode-short.pdf

build-pdf: manuscript
short-pdf: short-manuscript
build-pdf: book := sudocode
build-pdf: output := build
short-pdf: book := sudocode-short
short-pdf: output := build/short
short-pdf: tex-options := -usepretex='\def\SudocodeBuildDir{build/short}'

manuscript: output := build
short-manuscript: output := build/short
short-manuscript: edition := --short
manuscript short-manuscript:
	$(PYTHON) assemble.py --build-dir "$(output)" $(edition) $(TRANSCRIPTS)

build-pdf short-pdf:
	$(PANDOC) --from="$(MARKDOWN)" \
		--to=latex --top-level-division=chapter --no-highlight --lua-filter=voices.lua --lua-filter=navigation.lua \
		--output="$(output)/story.tex.tmp" "$(output)/story.md"
	@if cmp -s "$(output)/story.tex.tmp" "$(output)/story.tex"; then rm "$(output)/story.tex.tmp"; else mv "$(output)/story.tex.tmp" "$(output)/story.tex"; fi
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error -outdir="$(output)/latex" -jobname="$(book)" $(tex-options) master.tex
	@if [ ! -s "$(output)/$(book).pdf" ] || [ "$(output)/latex/$(book).pdf" -nt "$(output)/$(book).pdf" ]; then \
		$(QPDF) --check "$(output)/latex/$(book).pdf" && \
		cp "$(output)/latex/$(book).pdf" "$(output)/$(book).pdf.tmp" && \
		mv "$(output)/$(book).pdf.tmp" "$(output)/$(book).pdf"; \
	fi
	@if [ ! -s "$(book).pdf" ] || [ "$(output)/$(book).pdf" -nt "$(book).pdf" ]; then \
		cp "$(output)/$(book).pdf" "$(book).pdf.tmp" && \
		mv "$(book).pdf.tmp" "$(book).pdf"; \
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

publish: build-pdf $(BOOK_RELEASE)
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
	@printf '%s\n' 'make [build | open | short | publish | ebook | clean | install | develop | uninstall]'
	@printf '%s\n' 'make IMAGE_TRANSCRIPTS=1  (show draft OCR/ASCII alongside images)'

-include dictionary.mk
