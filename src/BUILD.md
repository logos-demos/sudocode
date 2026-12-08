# PDF build

Run `make pdf` from the vault root to build `src/sudocode.pdf`. Run `make`
or `make open-pdf` to build and open it in the default PDF viewer. Run
`make clean` to clear `src/build`.

Run `make short` to build and open `src/sudocode-short.pdf`. It follows
the manuscript's handoffs from the README through lost+found and
`/etc/group`, ending with the opening epigraph at `/root/bin/sleep`.

Run `make publish` from the vault root to build the vectorized PDF and
checked EPUB in `runtime/`. Set `PUBLISH_EBOOK=0` for the PDF alone. Run
`make ebook` for the checked EPUB alone. These targets locate the Root
Enterprise `book-release` tool or fetch a shallow Root Enterprise checkout
into `src/root-enterprise`. Set `BOOK_RELEASE` to use another copy of the tool.
The vectorized PDF uses Ghostscript and Poppler. EPUB builds use EPUBCheck.

The build uses Python 3, Pandoc, LuaLaTeX with latexmk, ImageMagick, and qpdf.
Edit the manuscript in the vault. The PDF opens with the full root README and
then prints the Markdown files in case-insensitive pathname order. Use the
directory contents and pathname index to look up pages in print. Wiki links
jump to files and headings in the PDF. Narrative jumps display the full
destination as `Goto: /path/name`, with `#Heading` for jumps within a file.
`assemble.py` adds that line for narrative handoffs conveyed by prose links or
the old reading order.

The build preserves meaningful single newlines in the manuscript. Centered
figures respect the available width and height and honor numeric Obsidian
width hints. When adding draft OCR or ASCII art, keep the original image
embed and put the draft after it inside a standalone `%% book-image-transcript`
comment closed with `%%` on its own line. Use a Markdown quote or a fenced
`text` block inside. Run `make IMAGE_TRANSCRIPTS=1` to print the drafts
alongside the original images. Run plain `make` to return to image-only
output, or use `OPEN=true` with either command to build without a viewer.

For Obsidian Publish, open **Publish changes** and select the vault's root
`README.md`. Use **Add linked** to select the notes one link away from the
current selection. Repeat for deeper links and review the selection before
publishing. Choose `publish.css` if the site needs the vault stylesheet.
The Publish filter excludes `src`, including the PDF and build sources.
