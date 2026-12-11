#!/usr/bin/env python3
"""Render the outlined Sudocode paperback wrap for a finished 7 x 10 interior."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent.parent
ARTWORK = ROOT / "pub/covers/sudocode.tex"
LOGO = ROOT / "src/ld-logo.tex"
README = ROOT / "mnt/root/README.md"
SUBPROCESS_ENV = {**os.environ, "LC_ALL": "C"}
TRIM_WIDTH, TRIM_HEIGHT = 504, 720  # PDF points
BLEED = 9  # 0.125 in
# KDP paperback stock in inches per page, with page limits for 7 x 10 in.
# https://kdp.amazon.com/en_US/help/topic/G201953020
# https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6
PAPER = {
    "white": (0.002252, 24, 828),
    "cream": (0.0025, 24, 776),
    "standard-color": (0.002252, 72, 600),
    "premium-color": (0.002347, 24, 828),
}


def run(*command, cwd=None, env=SUBPROCESS_ENV, input=None):
    return subprocess.check_output(command, cwd=cwd, env=env, input=input, text=True)


def readme_tex(path):
    markdown = path.read_text(encoding="utf-8-sig")
    # Use the terminal image's authored transcript on the vector-only cover.
    markdown = re.sub(
        r"(?ms)^!\[\[[^\]\n]+\]\]\n%% book-image-transcript\n```text\n(.*?)\n```\n%%$",
        lambda match: "\n\n".join(f"`{line}`" for line in match[1].splitlines()) + "\n",
        markdown,
    )
    markdown = re.sub(r"(?ms)^%%.*?^%%$", "", markdown)
    # Keep the manuscript's sections as paragraph breaks on the back panel.
    sections = re.split(r"(?m)^---[ \t]*$|(?=^Goto: )", markdown)
    markdown = "\n\n".join([sections[0], *(" ".join(section.split()) for section in sections[1:])])
    return run("pandoc", "--from=markdown+wikilinks_title_after_pipe-raw_tex",
               "--to=latex", input=markdown)


def check_interior_trim(interior):
    pages = int(run("qpdf", "--show-npages", interior))
    info = run("pdfinfo", "-f", "1", "-l", str(pages), "-box", interior)
    boxes = re.findall(r"^Page\s+\d+\s+(?:MediaBox|CropBox):\s+(.+)$", info, re.M)
    rotations = re.findall(r"^Page\s+\d+\s+rot:\s+(\d+)$", info, re.M)
    expected_box = (0, 0, TRIM_WIDTH, TRIM_HEIGHT)
    if len(boxes) != 2 * pages or any(tuple(map(float, box.split())) != expected_box for box in boxes):
        raise ValueError("all interior pages must have a 7 x 10 in MediaBox and CropBox")
    if rotations != ["0"] * pages:
        raise ValueError("all interior pages must be upright")
    return pages


def interior_pages(interior, paper):
    pages = check_interior_trim(interior)
    printed_pages = pages + pages % 2
    _, minimum, maximum = PAPER[paper]
    if not minimum <= printed_pages <= maximum:
        raise ValueError(f"{paper} requires {minimum} to {maximum} pages, got {pages}")
    return printed_pages


def render(interior, paper, output, readme=README, volume=0, prefix="/"):
    printed_pages = interior_pages(interior, paper)
    spine = printed_pages * PAPER[paper][0] * 72
    width = TRIM_WIDTH * 2 + spine + 2 * BLEED
    height = TRIM_HEIGHT + 2 * BLEED
    lengths = {
        "CoverWidth": width,
        "CoverHeight": height,
        "CoverBleed": BLEED,
        "CoverPanelCenter": TRIM_WIDTH / 2,
        "CoverFrontLeft": BLEED + TRIM_WIDTH + spine,
        "CoverSpineCenter": BLEED + TRIM_WIDTH + spine / 2,
        "CoverSpineSafeWidth": spine - 9,  # 0.0625 in clear at both folds
    }
    settings = "".join(f"\\def\\{name}{{{value:.7f}bp}}\n" for name, value in lengths.items())
    settings += (f"\\def\\CoverPrintedPages{{{printed_pages}}}\n"
                 f"\\def\\SudocodeVolume{{{volume}}}\n"
                 f"\\def\\SudocodePrefix{{{prefix}}}\n")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".cover-", dir=output.parent) as temporary:
        work = Path(temporary)
        (work / "cover.tex").write_text(settings + ARTWORK.read_text(encoding="utf-8"), encoding="utf-8")
        (work / "ld-logo.tex").write_bytes(LOGO.read_bytes())
        (work / "readme.tex").write_text(readme_tex(readme), encoding="utf-8")
        tex_env = {**SUBPROCESS_ENV, "TEXMFVAR": str(work.resolve() / "texmf-var")}
        # TikZ resolves absolute page positions from the first pass's aux file.
        for _ in range(2):
            run("lualatex", "-interaction=nonstopmode", "-halt-on-error", "cover.tex", cwd=work, env=tex_env)
        run("gs", "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.7", "-dAutoRotatePages=/None", "-dNoOutputFonts",
            "-sColorConversionStrategy=LeaveColorUnchanged", "-sOutputFile=outlined.pdf", "cover.pdf", cwd=work)
        candidate = work / "vectorized.pdf"
        run("qpdf", "--empty", "--pages", work / "outlined.pdf", "1-z", "--",
            "--remove-info", "--remove-metadata", "--deterministic-id", candidate)
        run("qpdf", "--check", candidate)
        info = run("pdfinfo", candidate)
        size = re.search(r"^Page size:\s+([\d.]+) x ([\d.]+) pts", info, re.M)
        if int(run("qpdf", "--show-npages", candidate)) != 1 or not size or any(
            abs(float(actual) - expected) > 0.02 for actual, expected in zip(size.groups(), (width, height))
        ):
            raise ValueError("the cover PDF has unexpected dimensions or page count")
        if run("pdffonts", candidate).splitlines()[2:] or run("pdfimages", "-list", candidate).splitlines()[2:]:
            raise ValueError("the cover PDF contains fonts or raster images")
        candidate.replace(output)
    print(f"Built {output} ({width/72:.6f} x {height/72:.3f} in, {printed_pages} pages, {paper})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("interior", type=Path)
    parser.add_argument("output", type=Path, nargs="?", help="omit to check the interior trim only")
    parser.add_argument("--paper", choices=PAPER, default="premium-color")
    parser.add_argument("--readme", type=Path, default=README)
    parser.add_argument("--volume", type=int, default=0)
    parser.add_argument("--prefix", default="/")
    args = parser.parse_args()
    if args.volume < 0:
        parser.error("--volume must be nonnegative")
    if not re.fullmatch(r"/[A-Za-z0-9./-]*", args.prefix):
        parser.error("--prefix must be an absolute path containing only letters, digits, periods, hyphens and slashes")
    if args.output is not None and args.interior.resolve() == args.output.resolve():
        parser.error("choose an output path separate from the interior")
    try:
        if args.output is None:
            check_interior_trim(args.interior)
        else:
            render(args.interior, args.paper, args.output, args.readme, args.volume, args.prefix)
    except subprocess.CalledProcessError as error:
        if error.output:
            print(error.output, file=sys.stderr)
        parser.exit(1, f"Sudocode cover: {error}\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Sudocode cover: {error}\n")


if __name__ == "__main__":
    main()
