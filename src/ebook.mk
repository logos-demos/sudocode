ifeq ($(VOLUME),0)
ebook-prompt := ~ \#
ebook-id := https://github.com/logos-demos/sudocode
else
ebook-prompt := ~ $$
ebook-id := https://github.com/logos-demos/sudocode\#users
endif

define release-ebook
( set -eu; \
assets=$$(mktemp -d "$(1)/.ebook.XXXXXX"); \
trap 'rm -r -- "$$assets"' EXIT; \
$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error -outdir="$$assets" \
	-usepretex='\def\SudocodeVolume{$(VOLUME)}' ebook-cover.tex >"$$assets/cover-build.log" || \
	{ cat "$$assets/cover-build.log" >&2; exit 1; }; \
pdftoppm -scale-to 2400 -singlefile -png "$$assets/ebook-cover.pdf" "$$assets/cover"; \
$(PYTHON) ebook_images.py "$(1)" "$$assets"; \
"$(BOOK_RELEASE)" ebook "$(1)/story.md" "$(2)" --from="$(MARKDOWN)" \
	--resource-path="$$assets" --lua-filter=dividers.lua --lua-filter=epub.lua \
	--css=ebook.css --template=ebook.html --no-highlight \
	--epub-cover-image="$$assets/cover.png" --split-level=2 --toc-depth=2 --metadata=toc-title:Directories \
	"--metadata=title:Sudocode — $(volume-label)" "--metadata=edition:$(volume-label)" \
	"--metadata=subtitle:$(subtitle)" "--metadata=prefix:$(prefix)" \
	'--metadata=prompt:$(ebook-prompt)' --metadata="identifier:$(ebook-id)" --metadata=lang:en )
endef

.PHONY: ebook-edition
ebook-edition: manuscript $(BOOK_RELEASE)
	@$(call release-ebook,$(output),../runtime/$(book).epub)
