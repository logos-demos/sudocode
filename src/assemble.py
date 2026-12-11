"""Lay out the vault by pathname and stage its figures for Pandoc."""

from __future__ import annotations

from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import os
import posixpath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unicodedata
from urllib.parse import unquote


DEFAULT_VAULT = Path(__file__).resolve().parent.parent / "mnt" / "root"
BUILD = Path(__file__).resolve().parent / "build"
SHORT_END = "root/bin/sleep.md"
ROOT_REBOOT = "bin/reboot.md"
ROOT_END = "boot/this/book/0x3-userspace/א.sh.md"
ROOT_REFERENCES = ("bin/bashbug.md", "bin/atbash.md")
ARCHIVE_PREFIX = "var/yamr/"
IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".tif", ".tiff", ".avif", ".pdf"}
HEADING = re.compile(r" {0,3}(#{1,6}) +(.*?)(?: +#+)?")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
INLINE = re.compile(r"(?<!\\)(!?)\[\[([^]\n]+)\]\]|(?P<fence>`+).*?(?P=fence)")
GOTO = re.compile(r"\bgoto\s*:?\s*$", re.IGNORECASE)
FOOTNOTE = re.compile(r"\[\^([^]\n]+)\]")
SPAN = re.compile(r"</?span(?: [^>]*?)?>", re.IGNORECASE)
CAPTION = re.compile(r'<span style="display: block; text-align: center; font-style: italic;">(.*?)</span>')
STYLED_SPAN = re.compile(r'<span class="(sudocode-(?:redactor|voice-zero|voice-one|voice-two|logo-text))">([^<>]+)</span>')
HTML_IMAGE = re.compile(r'(?i)<img\s+src="([^"]+)"([^>]*)>')
OBSIDIAN_COMMENT = re.compile(r"%%.*?%%")
TRANSCRIPT_MARKER = "%% book-image-transcript"
# Narrative handoffs written as prose links or implied by the old reading order.
CONTINUATIONS = {
    "sys/kernel/Bible.md": "sys/kernel/Authors.md",
    "sys/kernel/Authors.md": "sys/kernel/Creation.md",
    "lib/ld.so.md": "sys/kernel/Definition.md",
    "sys/kernel/Definition.md": "sys/devices/punchlines/1.md",
    "sys/devices/punchlines/1.md": "sys/devices/responses/1.md",
    "sys/devices/responses/1.md": "lost+found/fsck.md",
    "lost+found/fsck.md": "lost+found/1/1.md",
    "mnt/sinai.md": "lost+found/2/2.md",
    "sys/class/wakeup/wakeup0.md": "lost+found/2/2.md",
    "lost+found/4/1.md": "lost+found/4/2.md",
    "lost+found/4/2.md": "lost+found/4/3.md",
    "lost+found/4/3.md": "lost+found/4/4.md",
    "lost+found/4/5.md": "lost+found/5/1.md",
    "lost+found/5/1.md": "lost+found/5/2.md",
    "lost+found/5/2.md": "lost+found/5/3.md",
    "lost+found/5/3.md": "lost+found/5/4.md",
    "lost+found/5/4.md": "lost+found/5/5.md",
    "lost+found/5/5.md": "etc/begat.d/The Λ.md",
    "etc/group.md": "var/lib/rect.md",
    "boot/this/book/0x3-userspace/LD.c.md": "boot/this/book/0x3-userspace/0x31-ld.so.md#:wq",
}
IMAGE_ALIASES = {
    "zero/include/book/abraham-and-yahweh.png": "yamr/include/book/abraham-and-yahweh.png",
    "thompson-shell.jpg": "yamr/include/the-mus/unix/unix-history-shell-the-thompson-shell.jpg",
    **{name: "yamr/include/book/empirical-best-practices/autotools/autotools-" + name for name in (
        "die-gnu-autotools.jpg", "die-gnu-autotools-tweet.png", "bloated-autotools.png",
    )},
    **{name: "yamr/include/the-mus/unix/unix-history-" + name for name in (
        "doug-mcilroy-original-idea-of-pipes.png", "find-bugs-section-in-7th-edition-unix.png",
        "shell-the-thompson-shell.jpg",
    )},
}


def key(text):
    return unicodedata.normalize("NFC", text).casefold()


def heading_key(text):
    return key(text.strip().replace("`", ""))


def print_path(path):
    if path == "README.md":
        return "/boot"
    display = "/" + path.removesuffix(".md")
    if display.startswith(("/boot/", "/usr/boot/")):
        display = re.sub(r"(?<=/)0x[0-9a-fA-F]+-", "", display)
    return display


def path_code(path, section=""):
    fragment = "#" + section.replace("`", "").strip() if section else ""
    return "`" + print_path(path) + fragment + "`"


def figure_stem(path):
    return "print-" + sha256(path.encode()).hexdigest()[:16]


@cache
def note_lines(vault, path, transcripts=False):
    text = (vault / path).read_text(encoding="utf-8-sig")
    if path.removeprefix("usr/") == "boot/this/book/0x0-firmware/0x01-gen.sys.md":
        # Display the firmware register dump as a terminal block.
        text = re.sub(
            r"(?ms)^- Title: sudo code\n.*?^- Genre: pseudo code$",
            lambda match: "```text\n" + re.sub(r"\\([*\[\]])", r"\1", match[0]).expandtabs(4) + "\n```",
            text,
        )
    lines = text.splitlines()
    if len(lines) > 2 and lines[0] == "---" and re.match(r"[\w-]+:", lines[1]):
        closing = next((i for i, line in enumerate(lines[2:], 2) if line in ("---", "...")), None)
        if closing is not None:
            lines = lines[closing + 1:]

    result = []
    fence = None
    comment = False
    pending_transcript = None
    source_lines = iter(lines)
    for line in source_lines:
        if not fence and not comment and line == TRANSCRIPT_MARKER:
            transcript = []
            for hidden in source_lines:
                if hidden == "%%":
                    break
                transcript.append(hidden)
            else:
                raise ValueError(f"{path}: unclosed {TRANSCRIPT_MARKER} block")
            if transcripts:
                pending_transcript = [
                    ("\n", True),
                    *[("```{.text .image-transcript}" if line == "```text" else line, True)
                      for line in transcript],
                    ("\n", True),
                ]
            continue
        if pending_transcript:
            if CAPTION.fullmatch(line):
                result.extend([(line, False), *pending_transcript])
                pending_transcript = None
                continue
            result.extend(pending_transcript)
            pending_transcript = None
        marker = FENCE.fullmatch(line)
        if fence:
            result.append((line, True))
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue

        line = OBSIDIAN_COMMENT.sub("", line)
        if line.lstrip().startswith("%%"):
            comment = not comment
            continue
        if comment:
            continue
        if marker:
            fence = marker[1]
        result.append((line, bool(fence)))
    if pending_transcript:
        result.extend(pending_transcript)
    if fence:
        result.append((fence, True))
    return tuple(result)


@dataclass
class Note:
    anchor: str
    lines: tuple
    headings: dict
    symlink: str | None


class Vault:
    def __init__(self, root, transcripts=False, build=BUILD, short=False, prefix=None, base_vault=None,
                 *, root_volume=False, alphabetical=False, print_images=None):
        self.root = root
        self.transcripts = transcripts
        self.build = build
        self.print_images = print_images or {}
        self.files = {}
        self.names = defaultdict(list)
        for parent, directories, names in os.walk(self.root):
            directories[:] = [name for name in sorted(directories) if not name.startswith(".")]
            for name in sorted(names):
                path = (Path(parent) / name).relative_to(self.root)
                if path.suffix.lower() not in IMAGE_TYPES | {".md"}:
                    continue
                value = path.as_posix()
                self.files[key(value)] = value
                self.names[key(name)].append(value)
                if path.suffix.lower() == ".md":
                    self.names[key(path.stem)].append(value)

        self.notes = {}
        paths = sorted(
            (path for path in self.files.values() if path.lower().endswith(".md")),
            key=lambda path: (path != "README.md", key(print_path(path)), path),
        )
        for path in paths:
            source = self.root / path
            symlink = os.readlink(source) if source.is_symlink() else None
            lines = () if symlink is not None else note_lines(self.root, path, transcripts)
            anchor = "note-" + sha256(path.encode()).hexdigest()[:16]
            headings = {}
            for index, (line, code) in enumerate(lines, 1):
                if not code and (match := HEADING.fullmatch(line)):
                    headings.setdefault(heading_key(match[2]), f"{anchor}-heading-{index}")
            self.notes[path] = Note(anchor, lines, headings, symlink)

        self.continuations = CONTINUATIONS | {SHORT_END: ROOT_REBOOT} if root_volume else CONTINUATIONS
        if root_volume:
            self.edition = self.root_order()
        elif short:
            self.edition = self.short_order()
        elif prefix:
            self.edition = {path: note for path, note in self.notes.items() if path.startswith(prefix)}
        elif base_vault is not None:
            self.edition = {
                path: note for path, note in self.notes.items()
                if not path.startswith(ARCHIVE_PREFIX) and not os.path.lexists(base_vault / path)
            }
        else:
            self.edition = self.notes

        if alphabetical:
            # Keep the loader in front matter and order the remaining selected notes by pathname.
            self.edition = {path: note for path, note in self.notes.items() if path in self.edition}

        self.figures = {}
        self.missing_embeds = set()
        self.missing_gotos = set()
        self.explicit_gotos = set()
        self.printed = set()

    def resolve(self, target, source):
        normalized = unquote(target).lstrip("/")
        if not normalized:
            return source
        for candidate in (normalized, posixpath.join(posixpath.dirname(source), normalized)):
            candidate = posixpath.normpath(candidate)
            for variant in (candidate, candidate + ".md"):
                if value := self.files.get(key(variant)):
                    return value
        if normalized in IMAGE_ALIASES:
            return self.files.get(key(IMAGE_ALIASES[normalized]))

        options = self.names.get(key(posixpath.basename(normalized)), [])
        if "/" in normalized:
            # Older links spell out the mount path of the same vault.
            choices = [path for path in options if key(normalized).endswith(key(path.removesuffix(".md")))]
            if len(choices) == 1:
                return choices[0]
            return None
        if len(options) == 1:
            return options[0]
        if options:
            parent = Path(source).parent.parts

            def distance(path):
                candidate = Path(path).parent.parts
                common = len(os.path.commonprefix([parent, candidate]))
                return len(parent) + len(candidate) - 2 * common

            closest = sorted(options, key=lambda path: (distance(path), path))
            if distance(closest[0]) < distance(closest[1]):
                return closest[0]
        return None

    def next_notes(self, path):
        for line, code in self.notes[path].lines:
            if code:
                continue
            offset = 0
            for item in INLINE.finditer(line):
                if not item["fence"] and not item[1] and GOTO.search(line[offset:item.start()]):
                    target = item[2].partition("|")[0].partition("#")[0]
                    if (resolved := self.resolve(target, path)) in self.notes:
                        yield resolved
                offset = item.end()
        if (target := self.continuation(path)[0]) in self.notes:
            yield target

    def continuation(self, path):
        reference = self.continuations.get(path.removeprefix("usr/"))
        if reference is None:
            return None, ""
        target, _, section = reference.partition("#")
        if target not in self.notes:
            target = "usr/" + target
        return target, section

    def short_order(self, end=SHORT_END):
        order = {}
        pending = ["README.md"]
        while pending:
            path = pending.pop()
            if path in order:
                continue
            order[path] = self.notes[path]
            if path == end:
                return order
            pending.extend(reversed(list(self.next_notes(path))))
        raise SystemExit(f"The reading path does not reach {print_path(end)}.")

    def root_order(self):
        route = self.short_order(ROOT_END)
        order = {}
        for path, note in route.items():
            if path == ROOT_REBOOT:
                for reference in ROOT_REFERENCES:
                    if reference not in self.notes:
                        raise SystemExit(f"The root volume is missing {print_path(reference)}.")
                    if reference not in route:
                        order[reference] = self.notes[reference]
            order[path] = note
        return order

    def destination(self, path, section):
        if note := self.edition.get(path):
            return note.headings.get(heading_key(section)) if section else note.anchor
        return None

    def figure(self, path):
        if path in self.figures:
            return self.figures[path]

        source = self.root / path
        with source.open("rb") as image:
            header = image.read(10)
        extension = (".png" if header.startswith(b"\x89PNG\r\n\x1a\n") else
                     ".jpg" if header.startswith(b"\xff\xd8\xff") else
                     ".pdf" if header.startswith(b"%PDF-") else None)
        name = figure_stem(path) + (extension or ".png")
        target = self.build / "images" / name
        if not target.exists() or target.stat().st_mtime_ns < source.stat().st_mtime_ns:
            with TemporaryDirectory(dir=target.parent) as staging:
                temporary = Path(staging) / name
                if extension == ".pdf":
                    shutil.copyfile(source, temporary)
                else:
                    format_name = "jpeg" if extension == ".jpg" else "png"
                    conversion = subprocess.run(
                        ["magick", "-limit", "thread", "2", str(source) + "[0]", "-resize",
                         "2200x2200>", "-strip", "-quality", "88", f"{format_name}:{temporary}"],
                        capture_output=True, text=True,
                    )
                    if conversion.returncode:
                        print(f"{path}: {conversion.stderr.strip()}", file=sys.stderr)
                        self.figures[path] = None
                        return None
                temporary.replace(target)
        self.figures[path] = "images/" + name
        return self.figures[path]

    @staticmethod
    def link(label, destination):
        return f"[{label}](#{destination})"

    def path_link(self, path, destination, section=""):
        return self.link(path_code(path, section), destination) + "{.filepath}"

    def goto(self, path, section):
        label = "Return" if path in self.printed else "Goto"
        if destination := self.destination(path, section):
            return f"{label}: {self.path_link(path, destination, section)}"
        if path in self.notes and path not in self.edition:
            return f"{label}: {path_code(path, section)}"
        return None

    def image(self, path, width=""):
        if figure := self.figure(path):
            attributes = []
            if width:
                attributes.append(f"width={width}")
            if print_source := self.print_images.get(path):
                attributes.append(f'data-print-source="{print_source}"')
            suffix = "{" + " ".join(attributes) + "}" if attributes else ""
            return f"![]({figure}){suffix}"
        return None

    def wiki(self, match, source, anchor, ancestors, goto):
        embed, reference = match[1], match[2]
        target, _, alias = reference.partition("|")
        target, _, section = target.partition("#")
        path = self.resolve(target, source)
        label = alias or target or section
        label = re.sub(r"([\[\]])", r"\\\1", label)
        if embed:
            if path and Path(path).suffix.lower() in IMAGE_TYPES:
                if image := self.image(path, alias + "px" if alias.isdecimal() else ""):
                    return image
            elif path and path not in ancestors:
                lines = note_lines(self.root, path, self.transcripts)
                return "\n\n" + self.render(lines, path, anchor, (*ancestors, path)) + "\n\n"
            self.missing_embeds.add((source, reference))
            return f"*Figure unavailable: {label}*"

        destination = self.destination(path, section)
        if goto:
            if jump := self.goto(path, section):
                self.explicit_gotos.add((source, path))
                return jump
            self.missing_gotos.add((source, reference))
        destination = destination or self.destination(path, "")
        linked_label = self.link(label, destination) if destination else label
        return "Goto: " + linked_label if goto else linked_label

    def render(self, lines, path, anchor, ancestors):
        body = []
        for index, (line, code) in enumerate(lines, 1):
            if code:
                body.append(line)
                continue
            if line.strip() in ("~ #", "~ $"):
                body.append(f"`{line.strip()}`")
                continue
            if re.fullmatch(r"(?:<{7}.*|\|{7}.*|={7}|>{7}.*)", line):
                body.append(f"`{line}`")
                continue

            def footnotes(text):
                return FOOTNOTE.sub(lambda match: f"[^{anchor}-{match[1]}]", text)

            def html_image(match):
                target = match[1]
                width = re.search(r"width:\s*(\d+(?:%|px))", match[2])
                resolved = self.resolve(target, path)
                if resolved and (image := self.image(resolved, width[1] if width else "")):
                    return image
                self.missing_embeds.add((path, target))
                return f"*Figure unavailable: {target}*"

            line = CAPTION.sub(r"[_\1_]{.image-caption}", line)
            line = HTML_IMAGE.sub(html_image, line)
            line = STYLED_SPAN.sub(r"[\2]{.\1}", line)
            line = SPAN.sub("", line).replace("\xa0", " ")
            line = re.sub(r"^(\s*>\s*)\[![^\]]+\][+-]?\s*", r"\1", line)
            pieces = []
            offset = 0
            for item in INLINE.finditer(line):
                prefix = line[offset:item.start()]
                goto = GOTO.search(prefix) if not item["fence"] and not item[1] else None
                if goto:
                    prefix = prefix[:goto.start()]
                pieces.append(footnotes(prefix))
                pieces.append(item[0] if item["fence"] else
                              self.wiki(item, path, f"{anchor}-embed-{index}-{item.start()}", ancestors, goto))
                offset = item.end()
            pieces.append(footnotes(line[offset:]))
            converted = "".join(pieces)
            if match := HEADING.fullmatch(line):
                depth = "#" * min(6, len(match[1]) + 2)
                label = converted[len(match[1]):].strip().rstrip("#").rstrip()
                group_style = ""
                if path == "etc/group.md" and len(match[1]) == 2:
                    group_style = " .group-heading"
                    symbol, separator, name = label.partition(":")
                    symbol = re.sub(r"[\u0370-\u03ff\u1f00-\u1fff]", r"[\g<0>]{.group-symbol}", symbol)
                    symbol = symbol.replace("[Ϙ]{.group-symbol}", "[Ϙ]{.group-symbol .group-koppa}")
                    label = symbol + separator + name
                converted = f"{depth} {label} {{#{anchor}-heading-{index}{group_style}}}"
            body.append(converted)
        return "\n".join(body)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--image-transcripts", action="store_true",
                        help="show draft transcriptions alongside their original images")
    parser.add_argument("--vault", type=Path, default=DEFAULT_VAULT, help="path to the Obsidian vault")
    parser.add_argument("--build-dir", type=Path, default=BUILD, help="directory for the manuscript and figures")
    parser.add_argument("--print-images", type=Path, help="manifest of print image replacements")
    parser.add_argument("--alphabetical", action="store_true",
                        help="sort the selected notes by pathname and add a file list after the contents")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--short", action="store_true", help="follow the reading path through /root/bin/sleep")
    selection.add_argument("--root-volume", action="store_true", help="include the root volume's reboot ending")
    selection.add_argument("--prefix", help="print only notes under this vault-relative prefix")
    selection.add_argument("--base-vault", type=Path, help="print only notes whose paths are absent in this base vault")
    args = parser.parse_args()
    root = args.vault.resolve()
    if not (root / "README.md").is_file():
        parser.error(f"expected a vault README at {root / 'README.md'}")
    if args.base_vault is not None and not args.base_vault.is_dir():
        parser.error(f"base vault is not a directory: {args.base_vault}")
    prefix = args.prefix.strip("/") + "/" if args.prefix else None
    print_images = {}
    if args.print_images:
        entries = json.loads(args.print_images.read_text(encoding="utf-8"))
        print_images = {
            path: os.path.relpath(args.print_images.parent / entry["print"])
            for path, entry in entries.items() if "print" in entry
        }
    vault = Vault(root, args.image_transcripts, args.build_dir, args.short, prefix, args.base_vault,
                  root_volume=args.root_volume, alphabetical=args.alphabetical, print_images=print_images)
    if not vault.edition:
        parser.error(f"no notes in {root} matched the edition selection")
    (vault.build / "images").mkdir(parents=True, exist_ok=True)
    contents = ["::: {.directory-contents}\n:::"]
    if args.alphabetical:
        entries = {}
        for path, note in vault.edition.items():
            entries.setdefault(print_path(path), f"[{path_code(path)}](#{note.anchor})")
        file_list = "\n".join(entries[path] for path in sorted(entries, key=lambda path: (key(path), path)))
        contents.extend([
            "# `find / -type f | sort | uniq` {#file-index .unnumbered .unlisted}",
            "::: {.file-index}\n" + file_list + "\n:::",
        ])
    output = []
    if "README.md" not in vault.edition and (args.alphabetical or prefix or args.base_vault is not None):
        output.extend(contents)
    directory = None
    listed_lost_found = False
    chapter_prefix = prefix or ("usr/" if args.base_vault is not None else None)
    for path, note in vault.edition.items():
        if path == "README.md":
            output.append(f"# {path_code(path)} {{#{note.anchor} .filepath}}")
        else:
            parent, separator, _ = path.partition("/")
            chapter = parent if separator else ""
            if chapter_prefix and path.startswith(chapter_prefix):
                subdirectory, separator, _ = path[len(chapter_prefix):].partition("/")
                chapter = chapter_prefix + subdirectory if separator else chapter_prefix.rstrip("/")
            first_in_directory = chapter != directory
            if first_in_directory:
                directory = chapter
                chapter_path = f"/{chapter}/" if chapter else "/"
                output.append(f"# `{chapter_path}` {{.filepath}}")
                if chapter == "lost+found" and not listed_lost_found:
                    paths = sorted(
                        (entry for entry in vault.edition if entry.startswith("lost+found/")),
                        key=lambda entry: (entry != "lost+found/fsck.md", entry),
                    )
                    links = [f"[{path_code(entry)}](#{vault.edition[entry].anchor})" for entry in paths]
                    output.append("::: {.directory-listing}\n" + "\n".join(links) + "\n:::")
                    listed_lost_found = True
            page_break = "" if first_in_directory else " .file-page-break"
            output.append(f"## {path_code(path)} {{#{note.anchor} .filepath{page_break}}}")
        if note.symlink is not None:
            target = posixpath.normpath(posixpath.join(posixpath.dirname(path), note.symlink))
            if destination := vault.destination(target, ""):
                output.append(f"Symlink → {vault.path_link(target, destination)}")
            else:
                output.append(f"Symlink → `{note.symlink}`")
        else:
            body = vault.render(note.lines, path, note.anchor, (path,))
            output.append(body if body.strip() else "*Empty file*")
        target, section = vault.continuation(path)
        if target:
            if (path, target) not in vault.explicit_gotos:
                if jump := vault.goto(target, section):
                    output.append(jump)
                else:
                    vault.missing_gotos.add((path, target + ("#" + section if section else "")))
        if path == "README.md":
            output.extend(contents)
        vault.printed.add(path)

    if not (args.short or args.root_volume or args.alphabetical):
        index = [f"[`{print_path(path)}`](#{note.anchor})" for path, note in vault.edition.items()]
        output.extend(["# Pathname index {#pathname-index}", "::: {.pathname-index}\n" + "\n".join(index) + "\n:::"])
    if vault.missing_gotos:
        missing = "\n".join(f"{source}: {target}" for source, target in sorted(vault.missing_gotos))
        raise SystemExit(f"Could not resolve goto destinations:\n{missing}")
    with TemporaryDirectory(dir=vault.build) as staging:
        manuscript = Path(staging) / "story.md"
        manuscript.write_text("\n\n".join(output) + "\n", encoding="utf-8")
        manuscript.replace(vault.build / "story.md")
    for source, target in sorted(vault.missing_embeds):
        print(f"{source}: could not embed {target}", file=sys.stderr)


if __name__ == "__main__":
    main()
