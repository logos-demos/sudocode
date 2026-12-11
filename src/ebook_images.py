"""Stage smaller screen images without altering the print manuscript or figures."""

from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import shutil
import subprocess

from assemble import figure_stem


def screen_image(source, target, compact):
    if source.suffix == ".pdf":
        target = target.with_suffix(".png")
        subprocess.run(
            ["pdftoppm", "-png", "-singlefile", "-scale-to", "1800", source,
             target.with_suffix("")], check=True,
        )
        return target

    original_size = source.stat().st_size
    if original_size < (100_000 if compact else 150_000):
        shutil.copyfile(source, target)
        return target

    rendered = target
    options = ["-resize", "1800x1800>", "-strip", "-quality", "85"]
    if compact and (source.suffix == ".jpg" or is_opaque(source)):
        rendered = target.with_suffix(".jpg")
        options = ["-resize", "1440x1440>", "-strip", "-sampling-factor", "4:2:0", "-quality", "79"]
    return encode_smaller(source, target, rendered, options)


def encode_smaller(source, target, rendered, options):
    subprocess.run(
        ["magick", "-limit", "thread", "1", source, *options, rendered], check=True,
    )
    if rendered.stat().st_size < source.stat().st_size:
        return rendered
    rendered.unlink()
    shutil.copyfile(source, target)
    return target


def is_opaque(source):
    return subprocess.check_output(
        ["magick", "identify", "-format", "%[opaque]", source], text=True,
    ).strip().lower() == "true"


def load_choices(manifest):
    entries = json.loads(manifest.read_text(encoding="utf-8"))
    choices = {}
    for original, entry in entries.items():
        selected = entry.get("use")
        if selected is None:
            continue
        if selected == "original":
            choices[figure_stem(original)] = (selected, None, entry.get("alt", ""))
            continue
        if selected not in {"resize", "contrast", "ocr", "comic"} or selected not in entry:
            raise ValueError(f"{original}: no image variant named {selected!r}")
        variant = manifest.parent / entry[selected]
        expected = {".md"} if selected == "ocr" else {".png", ".jpg", ".jpeg"}
        if variant.suffix not in expected or not variant.is_file():
            raise ValueError(f"{original}: invalid {selected} variant: {variant}")
        choices[figure_stem(original)] = (selected, variant, entry.get("alt", ""))
    return choices


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("stage", type=Path)
    parser.add_argument("--choices", type=Path)
    parser.add_argument("--compact", action="store_true")
    args = parser.parse_args()
    try:
        choices = load_choices(args.choices) if args.choices else {}
    except (ValueError, OSError) as error:
        parser.error(str(error))
    story = (args.build / "story.md").read_text(encoding="utf-8")
    assets = sorted(set(re.findall(r"images/print-[0-9a-f]{16}\.(?:jpg|png|pdf)\b", story)))
    (args.stage / "images").mkdir()

    def stage_image(asset):
        source = args.build / asset
        target = args.stage / asset
        compact = args.compact
        alt = ""
        if choice := choices.get(source.stem):
            strategy, variant, alt = choice
            if strategy == "ocr":
                return asset, {"markdown": variant.read_text(encoding="utf-8")}
            if variant:
                target = target.with_suffix(variant.suffix)
                if (
                    compact and strategy == "comic" and variant.suffix == ".png"
                    and variant.stat().st_size >= 500_000 and is_opaque(variant)
                ):
                    # Keep the original dimensions and full chroma for colored lettering.
                    options = ["-strip", "-sampling-factor", "4:4:4", "-quality", "84"]
                    target = encode_smaller(variant, target, target.with_suffix(".jpg"), options)
                else:
                    shutil.copyfile(variant, target)
                return asset, {"src": target.relative_to(args.stage).as_posix(), "alt": alt}
            compact = False
        target = screen_image(source, target, compact)
        return asset, {"src": target.relative_to(args.stage).as_posix(), "alt": alt}

    with ThreadPoolExecutor(max_workers=4) as pool:
        catalog = dict(pool.map(stage_image, assets))
    (args.stage / "images.json").write_text(json.dumps(catalog), encoding="utf-8")


if __name__ == "__main__":
    main()
