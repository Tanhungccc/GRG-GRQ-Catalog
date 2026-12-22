#!/usr/bin/env python3
"""Package PASA Paper #1 Overleaf archive from the verified paper/pasa_paper1 directory."""
import argparse
import json
import os
import zipfile
from pathlib import Path


def main():
    repo_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-zip",
        default=str(repo_root / "paper" / "pasa_paper1_overleaf.zip"),
        help="Output Overleaf ZIP path",
    )
    args = parser.parse_args()

    paper_dir = repo_root / "paper" / "pasa_paper1"
    master = json.loads((repo_root / "catalog" / "paper1_master_grg_catalog.json").read_text(encoding="utf-8"))
    out_zip = Path(args.out_zip)
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    if out_zip.exists():
        out_zip.unlink()

    required = ["main.tex", "tables_generated.tex", "references.bib", "pasa.cls", "pasa-mnras.bst"]
    for fn in required:
        if not (paper_dir / fn).is_file():
            raise FileNotFoundError(f"Missing required manuscript file: {paper_dir / fn}")

    added = []
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fn in required:
            zf.write(paper_dir / fn, arcname=fn)
            added.append(fn)
        for fp in sorted(p for p in (paper_dir / "figures").iterdir() if p.suffix in (".png", ".jpg")):
            rel = fp.relative_to(paper_dir).as_posix()
            zf.write(fp, arcname=rel)
            added.append(rel)

    print(
        f"Packaged Overleaf ZIP v{master['version']}: {out_zip} "
        f"({out_zip.stat().st_size:,} bytes, {len(added)} files; "
        f"T1={master['table1_n_zspec']}, T2={master['table2_n_zphot']}, Total={master['total_active_candidates']})"
    )


if __name__ == "__main__":
    main()
