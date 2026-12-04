# PDF build

Run `make` from the vault root to write `src/build/sudocode.pdf`. Run
`make open` to open it in the default PDF viewer or `make clean` to clear
the generated files.

The build uses Python 3, Pandoc, LuaLaTeX with latexmk, ImageMagick, and qpdf.
Edit the manuscript in the vault. The reading order and typesetting live
here in `src`.

For Obsidian Publish, open **Publish changes** and select the vault's root
`README.md`. Use **Add linked** to select the notes one link away from the
current selection. Repeat for deeper links and review the selection before
publishing. Choose `publish.css` if the site needs the vault stylesheet.
The Publish filter excludes `src`, including the PDF and build sources.
