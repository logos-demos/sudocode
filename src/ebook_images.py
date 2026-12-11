"""Stage smaller screen images without altering the print manuscript or figures."""

from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import shutil
import subprocess


def screen_image(source, target):
    if source.suffix == ".pdf":
        subprocess.run(
            ["pdftoppm", "-png", "-singlefile", "-scale-to", "1800", source,
             target.with_suffix("")], check=True,
        )
        return
    # Keep small line art, diagrams and screenshots in their original encoding.
    if source.stat().st_size < 150_000:
        shutil.copyfile(source, target)
        return
    subprocess.run(
        ["magick", "-limit", "thread", "1", source, "-resize", "1800x1800>",
         "-strip", "-quality", "85", target], check=True,
    )
    if target.stat().st_size > source.stat().st_size:
        shutil.copyfile(source, target)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("stage", type=Path)
    args = parser.parse_args()
    story = (args.build / "story.md").read_text(encoding="utf-8")
    assets = sorted(set(re.findall(r"images/print-[0-9a-f]{16}\.(?:jpg|png|pdf)\b", story)))
    (args.stage / "images").mkdir()

    def stage_image(asset):
        source = args.build / asset
        target = args.stage / asset
        screen_image(source, target.with_suffix(".png") if source.suffix == ".pdf" else target)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(stage_image, assets))


if __name__ == "__main__":
    main()
