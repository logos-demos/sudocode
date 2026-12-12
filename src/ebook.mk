# Keep the existing publication identifiers so readers recognize later builds of each volume.
ifeq ($(VOLUME),0)
ebook-id := https://github.com/logos-demos/sudocode
ifneq ($(EBOOK_IMAGES),original)
ebook-image-profile := --compact --choices ../pub/ebook/images.json
endif
else
ebook-id := https://github.com/logos-demos/sudocode\#users
endif

define release-ebook
( set -eu; \
assets=$$(mktemp -d "$(1)/.ebook.XXXXXX"); \
trap 'rm -r -- "$$assets"' EXIT; \
$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error -outdir="$$assets" \
	-usepretex='\def\SudocodeVolume{$(VOLUME)}' ebook-cover.tex >"$$assets/cover-build.log" || \
	{ cat "$$assets/cover-build.log" >&2; exit 1; }; \
pdftoppm -f 1 -scale-to 2400 -singlefile -png "$$assets/ebook-cover.pdf" "$$assets/cover"; \
pdftocairo -f 2 -l 2 -svg "$$assets/ebook-cover.pdf" "$$assets/title-page.svg"; \
sed -e '1{/^<?xml/d;}' -e 's/^<svg /<svg aria-hidden="true" /' "$$assets/title-page.svg" >"$$assets/title-page.html"; \
$(PYTHON) ebook_images.py "$(1)" "$$assets" $(ebook-image-profile); \
SUDOCODE_EPUB_IMAGES="$$assets/images.json" \
"$(BOOK_RELEASE)" ebook "$(1)/story.md" "$(2)" --from="$(MARKDOWN)" \
	--resource-path="$$assets" --lua-filter=dividers.lua --lua-filter=epub.lua --lua-filter=code-examples.lua \
	--css=ebook.css --template=ebook.html --no-highlight \
	--epub-embed-font=../pub/ebook/fonts/DejaVuSans-Bold-logo.ttf \
	--epub-embed-font=../pub/ebook/fonts/DejaVuSansMono.ttf \
	--epub-cover-image="$$assets/cover.png" --include-before-body="$$assets/title-page.html" \
	--split-level=1 --table-of-contents=false --toc-depth=1 --metadata=toc-title:Files \
	"--metadata=title:Sudocode — $(volume-label)" "--metadata=subtitle:$(subtitle)" \
	--metadata="identifier:$(ebook-id)" --metadata=lang:en )
endef

.PHONY: ebook-edition
ebook-edition: manuscript $(BOOK_RELEASE)
	@$(call release-ebook,$(output),../runtime/$(book).epub)
