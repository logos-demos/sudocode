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
VOLUME ?= 0
ROOT_VAULT_URL ?= https://github.com/thedynamiclinker/the-book-of-roots.git
USER_VAULT_URL ?= https://github.com/thedynamiclinker/the-book-of-users.git
ROOT_VAULT := ../mnt/root
USER_VAULT := ../mnt/user

ifeq ($(VOLUME),0)
vault := $(ROOT_VAULT)
prefix := /
edition := --root-volume
subtitle := The Book of Roots
book := sudocode
output := build/short
KDP_DIR := ../pub/kdp
else ifeq ($(VOLUME),1)
vault := $(USER_VAULT)
prefix := /usr
edition := --base-vault "$(ROOT_VAULT)"
subtitle := The Book of Users
book := sudocode-usr
output := build/users
KDP_DIR := ../pub/kdp/usr
else
$(error Unknown VOLUME "$(VOLUME)". Choose 0 for / or 1 for /usr)
endif

KDP_INTERIOR := $(KDP_DIR)/sudocode-interior-vectorized.pdf
KDP_SOURCE := $(output)/sudocode-kdp.pdf
COVER_OUTPUT ?= $(if $(filter 0,$(VOLUME)),build,$(output))/sudocode-cover-vectorized.pdf
# A cached interior can belong to an earlier trim size.
COVER_INPUT = $(or $(COVER_INTERIOR),$(shell \
	for interior in "$(KDP_INTERIOR)" "$(KDP_SOURCE)"; do \
		if test -s "$$interior" && $(PYTHON) kdp_cover.py "$$interior" 2>/dev/null; then \
			printf '%s\n' "$$interior"; break; \
		fi; \
	done))
COVER_OPTIONS = --paper "$(KDP_PAPER)" --volume "$(VOLUME)" --prefix "$(prefix)" --readme "$(vault)/README.md"
MARKDOWN := markdown+hard_line_breaks-implicit_figures-yaml_metadata_block-raw_tex-simple_tables-multiline_tables-grid_tables-blank_before_header
TRANSCRIPTS := $(if $(filter 1,$(IMAGE_TRANSCRIPTS)),--image-transcripts)

.PHONY: clone pull build build-pdf short short-pdf kdp-interior manuscript short-manuscript story-tex short-story-tex open publish publish-kdp cover ebook clean help

clone:
	@mkdir -p ../mnt
	@set -eu; \
	{ flock 9; \
	  if [ ! -e "$(ROOT_VAULT)/.git" ]; then git clone --branch master -- "$(ROOT_VAULT_URL)" "$(ROOT_VAULT)"; fi; \
	  if [ ! -e "$(USER_VAULT)/.git" ]; then git clone --branch master -- "$(USER_VAULT_URL)" "$(USER_VAULT)"; fi; \
	} 9>../mnt/.vaults.lock

pull: clone
	@set -eu; \
	{ flock 9; \
	  git -C "$(ROOT_VAULT)" pull --ff-only origin master; \
	  git -C "$(USER_VAULT)" pull --ff-only origin master; \
	} 9>../mnt/.vaults.lock

build: build-pdf
	$(OPEN) "$(book).pdf"

short: short-pdf
	$(OPEN) sudocode-short.pdf

ifeq ($(VOLUME),0)
short-pdf: build-pdf
	@if [ ! -s sudocode-short.pdf ] || [ "$(output)/sudocode.pdf" -nt sudocode-short.pdf ]; then \
		cp "$(output)/sudocode.pdf" sudocode-short.pdf.tmp && \
		mv sudocode-short.pdf.tmp sudocode-short.pdf; \
	fi
short-manuscript: manuscript
short-story-tex: story-tex
else
short-pdf short-manuscript short-story-tex:
	$(MAKE) VOLUME=0 $@
endif

build-pdf kdp-interior: story-tex
build-pdf: reading-pdf := $(book).pdf
kdp-interior: book := sudocode-kdp
kdp-interior: print-options := \def\SudocodePrint{}
tex-options = -usepretex='\def\SudocodeBuildDir{$(output)}\def\SudocodeVolume{$(VOLUME)}\def\SudocodePrefix{$(prefix)}$(print-options)'

manuscript: pull
	flock -s ../mnt/.vaults.lock $(PYTHON) assemble.py --vault "$(vault)" --build-dir "$(output)" $(edition) $(TRANSCRIPTS)

story-tex: manuscript
story-tex:
	$(PANDOC) --from="$(MARKDOWN)" \
		--to=latex --top-level-division=chapter --no-highlight --lua-filter=voices.lua --lua-filter=navigation.lua \
		--output="$(output)/story.tex.tmp" "$(output)/story.md"
	@if cmp -s "$(output)/story.tex.tmp" "$(output)/story.tex"; then rm "$(output)/story.tex.tmp"; else mv "$(output)/story.tex.tmp" "$(output)/story.tex"; fi

build-pdf kdp-interior:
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
	--resource-path="$(1)" --lua-filter=epub.lua --metadata=title:Sudocode "--metadata=subtitle:$(subtitle)" \
	--metadata=lang:en --metadata=identifier:https://github.com/logos-demos/sudocode
endef

ebook: manuscript $(BOOK_RELEASE)
	$(call release-ebook,$(output),../runtime/$(book).epub)

.SECONDEXPANSION:
cover: pull $$(if $$(COVER_INPUT),,kdp-interior)
	flock -s ../mnt/.vaults.lock $(PYTHON) kdp_cover.py "$(or $(COVER_INPUT),$(KDP_SOURCE))" "$(COVER_OUTPUT)" $(COVER_OPTIONS)

publish-kdp: pull $(if $(COVER_INTERIOR),,kdp-interior $(BOOK_RELEASE))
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
	flock -s ../mnt/.vaults.lock $(PYTHON) kdp_cover.py "$$interior" "$$stage/sudocode-cover-vectorized.pdf" $(COVER_OPTIONS); \
	( flock 9; mv -f -- "$$stage"/*.pdf "$(KDP_DIR)/" ) 9>"$(KDP_DIR)/.publish.lock"

publish: build-pdf $(BOOK_RELEASE) $(if $(filter 0,$(VOLUME)),publish-kdp)
	@set -eu; \
	mkdir -p ../runtime; \
	stage=$$(mktemp -d ../runtime/.publish.XXXXXX); \
	trap 'rm -r -- "$$stage"' EXIT; \
	"$(BOOK_RELEASE)" vectorize "$(book).pdf" "$$stage/$(book)-vectorized.pdf"; \
	if [ "$(PUBLISH_EBOOK)" = 1 ]; then \
		$(call release-ebook,$(output),$$stage/$(book).epub); \
	fi; \
	( flock 9; mv -f -- "$$stage"/* ../runtime/ ) 9>../runtime/.publish.lock

clean:
	rm -rf build

help:
	@printf '%s\n' 'make [clone | pull | build | open | short | publish | publish-kdp | cover | ebook | clean | install | develop | uninstall]'
	@printf '%s\n' 'VOLUME=0 builds / (default). VOLUME=1 builds The Book of Users additions.' \
		'make publish-kdp  (prepare the selected paperback PDFs in pub/kdp/)' \
		'make cover COVER_INTERIOR=path/to/interior.pdf  (render a wrap for a finished interior)'
	@printf '%s\n' 'make IMAGE_TRANSCRIPTS=1  (show draft OCR/ASCII alongside images)'

-include dictionary.mk
