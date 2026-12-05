# PDF build

Run `make` or `make open` from the vault root to build the PDF, copy it to
`src/sudocode.pdf`, and open that copy in the default PDF viewer. Run
`make clean` to clear `src/build`.

The build uses Python 3, Pandoc, LuaLaTeX with latexmk, ImageMagick, and qpdf.
Edit the manuscript in the vault. The PDF opens with the full root README and
then prints the Markdown files in case-insensitive pathname order. The
directory contents and full pathname index give print readers page numbers.
Wiki links jump to files and headings in the PDF and carry their destination
page numbers in print. `assemble.py` supplies the few narrative handoffs
that used to depend on adjacent pages.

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
