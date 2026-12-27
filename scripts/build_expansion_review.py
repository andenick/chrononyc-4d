"""Build a private HTML review and matching source register entirely offline."""
import argparse
import csv
from pathlib import Path

from chrononyc.expansion import ROOT, build_atlas, catalog


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="Dedicated local review directory")
    folder = parser.parse_args().out.resolve()
    if any(folder.is_relative_to((ROOT / d).resolve()) for d in ("viewer","r2_dist","web")):
        parser.error("Use a separate local review directory outside the web trees")
    html = build_atlas()
    folder.mkdir(parents=True, exist_ok=True)
    atlas = folder / "ChronoNYC-Field-Atlas.html"
    atlas.write_text(html, encoding="utf-8")
    fields = ["id","name","provider","area","status","tier","period","use","caveat","url",
              "union_square","astoria_33_31","export_allowed_public_tiles"]
    with (folder / "ChronoNYC-Sources.csv").open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for source in catalog():
            writer.writerow({**source, **source.get("counts",{})})
    print(atlas, atlas.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
