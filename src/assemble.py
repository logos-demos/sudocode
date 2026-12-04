"""Lay out the selected vault notes and their figures for Pandoc."""

from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from pathlib import Path
import os
import posixpath
import re
import shutil
import subprocess
import sys
import unicodedata
from urllib.parse import unquote


VAULT = Path(__file__).resolve().parent.parent
BUILD = Path(__file__).resolve().parent / "build"
IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".tif", ".tiff", ".avif", ".pdf"}
HEADING = re.compile(r" {0,3}(#{1,6}) +(.*?)(?: +#+)?")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
INLINE = re.compile(r"(?<!\\)(!?)\[\[([^]\n]+)\]\]|(?P<fence>`+).*?(?P=fence)")
FOOTNOTE = re.compile(r"\[\^([^]\n]+)\]")
SPAN = re.compile(r"</?span(?: [^>]*?)?>", re.IGNORECASE)
OBSIDIAN_COMMENT = re.compile(r"%%.*?%%")


def key(text):
    return unicodedata.normalize("NFC", text).casefold()


def heading_key(text):
    return key(text.strip().replace("`", ""))


@cache
def note_lines(path):
    text = (VAULT / path).read_text(encoding="utf-8-sig")
    if path == "lost+found/3/4.md":
        # The manuscript currently contains two byte-for-byte copies of this section.
        marker = "### Or: Formal Function Theory"
        first, second = text.find(marker), text.rfind(marker)
        if 0 <= first < second and text[first:second] == text[second:]:
            text = text[:second]
    if path == "boot/this/book/0x0-firmware/0x01-gen.sys.md":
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
    for line in lines:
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
    return tuple(result)


@dataclass
class Note:
    path: str
    title: str
    anchor: str
    lines: tuple
    headings: dict
    bare: bool = False


def select_notes():
    chapters = []
    number = 0
    for entry in (BUILD.parent / "chapters.txt").read_text(encoding="utf-8").splitlines():
        if not entry:
            continue
        if entry.startswith("# "):
            chapters.append((entry[2:], []))
            continue
        path, _, heading_range = entry.partition("#")
        start, _, end = heading_range.partition(">")
        lines = note_lines(path)
        headings = {
            heading_key(match[2]): index
            for index, (line, code) in enumerate(lines)
            if not code and (match := HEADING.fullmatch(line))
        }
        if start and heading_key(start) not in headings:
            raise ValueError(f"{path}: missing heading {start}")
        if end and heading_key(end) not in headings:
            raise ValueError(f"{path}: missing heading {end}")
        first = headings[heading_key(start)] + 1 if start else 0
        last = headings[heading_key(end)] if end else len(lines)
        title, items = chapters[-1]
        path_title = "/" + path.removesuffix(".md")
        number += 1
        anchor = f"note-{number}"
        anchors = {
            label: f"{anchor}-heading-{index - first + 1}"
            for label, index in headings.items()
            if first <= index < last
        }
        if start:
            anchors[heading_key(start)] = anchor
        items.append(Note(path, start or path_title, anchor, lines[first:last], anchors,
                          path == "README.md" or path_title == title and title == "/root/bin/sleep"))
    return chapters


class Vault:
    def __init__(self, chapters):
        self.selected = defaultdict(list)
        for _, notes in chapters:
            for note in notes:
                self.selected[note.path].append(note)
        self.files = {}
        self.names = defaultdict(list)
        for parent, directories, names in os.walk(VAULT):
            directories[:] = [name for name in sorted(directories) if not name.startswith(".")
                              and not (Path(parent) == VAULT and name in {"src", "compilation"})]
            for name in sorted(names):
                path = (Path(parent) / name).relative_to(VAULT)
                if path.suffix.lower() not in IMAGE_TYPES | {".md"}:
                    continue
                value = path.as_posix()
                self.files[key(value)] = value
                self.names[key(name)].append(value)
                if path.suffix.lower() == ".md":
                    self.names[key(path.stem)].append(value)

        self.figures = {}
        self.missing_embeds = set()

    def resolve(self, target, source):
        normalized = unquote(target).lstrip("/")
        if not normalized:
            return source
        for candidate in (normalized, posixpath.join(posixpath.dirname(source), normalized)):
            candidate = posixpath.normpath(candidate)
            for variant in (candidate, candidate + ".md"):
                if value := self.files.get(key(variant)):
                    return value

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

    def destination(self, path, section):
        notes = self.selected.get(path, [])
        if section:
            for note in notes:
                if anchor := note.headings.get(heading_key(section)):
                    return anchor
        return notes[0].anchor if notes else None

    def figure(self, path):
        if path in self.figures:
            return self.figures[path]

        source = VAULT / path
        with source.open("rb") as image:
            header = image.read(10)
        extension = (".png" if header.startswith(b"\x89PNG\r\n\x1a\n") else
                     ".jpg" if header.startswith(b"\xff\xd8\xff") else
                     ".pdf" if header.startswith(b"%PDF-") else None)
        name = "print-" + sha256(path.encode()).hexdigest()[:16] + (extension or ".png")
        target = BUILD / "images" / name
        if not target.exists() or target.stat().st_mtime_ns < source.stat().st_mtime_ns:
            temporary = target.with_suffix(".tmp")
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
                    temporary.unlink(missing_ok=True)
                    print(f"{path}: {conversion.stderr.strip()}", file=sys.stderr)
                    self.figures[path] = None
                    return None
            temporary.replace(target)
        self.figures[path] = "images/" + name
        return self.figures[path]

    def wiki(self, match, source, ancestors):
        embed, reference = match[1], match[2]
        target, _, alias = reference.partition("|")
        target, _, section = target.partition("#")
        path = self.resolve(target, source)
        label = alias or target or section
        label = re.sub(r"([\[\]])", r"\\\1", label)
        if embed:
            if path and Path(path).suffix.lower() in IMAGE_TYPES:
                if figure := self.figure(path):
                    return f"![]({figure})"
            elif path and path not in ancestors:
                lines = note_lines(path)
                anchor = "embed-" + sha256(path.encode()).hexdigest()[:16]
                return "\n\n" + self.render(lines, path, anchor, (), (*ancestors, path)) + "\n\n"
            self.missing_embeds.add((source, reference))
            return f"*Figure unavailable: {label}*"

        destination = self.destination(path, section)
        return f"[{label}](#{destination})" if destination else label

    def render(self, lines, path, anchor, headings, ancestors):
        body = []
        for index, (line, code) in enumerate(lines, 1):
            if code:
                body.append(line)
                continue
            if line.strip() in ("~ #", "~ $"):
                body.append(f"`{line.strip()}`")
                continue

            def footnotes(text):
                return FOOTNOTE.sub(lambda match: f"[^{anchor}-{match[1]}]", text)

            line = SPAN.sub("", line).replace("\xa0", " ")
            line = re.sub(r"^(\s*>\s*)\[![^\]]+\][+-]?\s*", r"\1", line)
            pieces = []
            offset = 0
            for item in INLINE.finditer(line):
                pieces.append(footnotes(line[offset:item.start()]))
                pieces.append(item[0] if item["fence"] else self.wiki(item, path, ancestors))
                offset = item.end()
            pieces.append(footnotes(line[offset:]))
            converted = "".join(pieces)
            if headings and (match := HEADING.fullmatch(line)):
                depth = "#" * min(6, len(match[1]) + 2)
                label = converted[len(match[1]):].strip().rstrip("#").rstrip()
                converted = f"{depth} {label} {{#{anchor}-heading-{index}}}"
            body.append(converted)
        return "\n".join(body)


def main():
    chapters = select_notes()
    vault = Vault(chapters)
    (BUILD / "images").mkdir(parents=True, exist_ok=True)
    output = []
    for index, (title, notes) in enumerate(chapters, 1):
        output.append(f"# {title} {{#chapter-{index}}}")
        for note in notes:
            if note.bare:
                output.append(f"[]{{#{note.anchor}}}")
            else:
                output.append(f"## {note.title} {{#{note.anchor}}}")
            output.append(vault.render(note.lines, note.path, note.anchor, note.headings, (note.path,)))
    (BUILD / "story.md").write_text("\n\n".join(output) + "\n", encoding="utf-8")
    for source, target in sorted(vault.missing_embeds):
        print(f"{source}: could not embed {target}", file=sys.stderr)


if __name__ == "__main__":
    main()
