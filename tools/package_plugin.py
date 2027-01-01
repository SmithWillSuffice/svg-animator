#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build an installation ZIP with the plugin registration at its archive root."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path,
                        default=ROOT / "dist/svg_animator_v0.2.zip")
    args = parser.parse_args()
    output = args.output.resolve()
    files = [ROOT / "svg_animator.desktop", ROOT / "LICENSE", ROOT / "README.md",
             ROOT / "CHANGELOG.md"]
    files += sorted((ROOT / "svg_animator").glob("*.py"))
    files += sorted(p for p in (ROOT / "examples").rglob("*") if p.is_file()
                    and p.suffix in (".json", ".svg"))
    files += sorted((ROOT / "docs/images").glob("*.png"))
    if output in files:
        parser.error("Output must not overwrite a source file.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(ROOT))
    print(output)


if __name__ == "__main__":
    main()
