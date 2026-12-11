# PDF build

Run `make` or `make pdf` from the publication repository to build and open
`src/sudocode.pdf` for Vol 0 (`/`). Run `make VOLUME=1` for Vol 1 (`/usr`),
which builds and opens `src/sudocode-usr.pdf`. Use `make build-pdf` to build
without a viewer. Run `make clean` to clear `src/build`.

Run `make short` to build and open Vol 0 as `src/sudocode-short.pdf`. It follows
the manuscript's handoffs from the README through lost+found and
`/etc/group` to `/root/bin/sleep`. From there, the Gotos lead through
`/bin/reboot` and end at the creation shell, `/boot/this/book/0x3-userspace/א.sh`.
The last Goto points back to the earlier `/lost+found/fsck` scene. The printed
`/bin/bashbug` and `/bin/atbash` pages sit just before reboot and can be
opened by pathname.
To assemble only the earlier route through sleep, run
`python3 src/assemble.py --short`.

Run `make clone` to clone both vaults at `mnt/root` and `mnt/user`, or
`make pull` to clone and fast-forward both mounts. All book builds run
`make pull` before reading the vaults. Set `ROOT_VAULT_URL` and
`USER_VAULT_URL` to select alternate remotes on the initial clone.

Run `make publish` to build the vectorized PDF and checked EPUB in `runtime/`.
The Vol 0 release also builds the KDP paperback pair in `pub/kdp/`.
Set `PUBLISH_EBOOK=0` to skip the EPUB. Run
`make ebook` for the checked EPUB alone. These targets locate the Logos Demos
`book-release` tool or fetch a shallow checkout into `src/logos-demos`.
Set `BOOK_RELEASE` to use another copy of the tool.
The vectorized PDF uses Ghostscript and Poppler. EPUB builds use EPUBCheck.

Run `make publish-kdp` for the Vol 0 paperback interior and wrap in
`pub/kdp/`. Run `make publish-kdp VOLUME=1` for the Vol 1 pair in
`pub/kdp/usr/`. Both use a 7 × 10 inch no-bleed interior with inset
title-page artwork. The cover uses a ⅛-inch bleed and a spine sized from the
outlined interior. The default is
`KDP_PAPER=premium-color`. Choose `standard-color`,
`white`, or `cream` if that matches the KDP print setup. To package an existing
outlined interior, pass `COVER_INTERIOR=/path/to/interior.pdf`. Run `make cover`
to render a standalone wrap from a 7 × 10 packaged or built interior. It
builds a fresh interior if the cached copies use an older trim. The wrap
goes in `src/build/` for Vol 0 and `src/build/users/` for Vol 1.
Pass `COVER_INTERIOR` for a different interior and `COVER_OUTPUT`
for a different destination. The cover artwork is in `pub/covers/sudocode.tex`.

The build uses Git, flock, Python 3, Pandoc, LuaLaTeX with latexmk, ImageMagick,
and qpdf.
The cover uses the TikZ and adjustbox LaTeX packages.
Edit the manuscripts in the vault repositories. Vol 0 opens with the full root
README and follows the reading order. Vol 1 prints Markdown notes whose paths
are present in The Book of Users and absent from The Book of Roots. These
additions can live under `/usr`, `/etc`, or any other directory. Vol 1 uses
case-insensitive pathname order and includes a pathname index.
Merge the roots vault's `master` into the users vault to carry shared edits
forward. The users manuscript can also refer to shared notes and media.
Keep unpublished fragments in the Users vault under `var/yamr/`. The regular
Users build leaves these files in the vault for later editing. Mark any new
redactor prose with `<span class="sudocode-redactor">…</span>` to render it
in blue in the PDF, EPUB, and vault preview.
Wiki links jump to files and headings within the volume. Narrative jumps display the full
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

For Obsidian Publish, open the corresponding authoring vault and select its
site from **Publish changes**. Start the selection with the vault's root
`README.md`. Use **Add linked** to select the notes one link away from the
current selection. Repeat for deeper links and review the selection before
publishing. Include `publish.css` to use the vault's Publish stylesheet.
