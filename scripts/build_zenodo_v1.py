#!/usr/bin/env python3
"""Build a reproducible Zenodo archival catalog package using repo-relative paths."""
import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path


def normalize_lf(directory: Path):
    text_exts = {".md", ".csv", ".json", ".cff", ".txt", ".py"}
    for fp in directory.rglob("*"):
        if fp.is_file() and fp.suffix.lower() in text_exts:
            raw = fp.read_bytes()
            if b"\r\n" in raw:
                fp.write_bytes(raw.replace(b"\r\n", b"\n"))


def write_sha256_manifest(directory: Path) -> int:
    files = sorted(
        fp for fp in directory.rglob("*")
        if fp.is_file() and fp.name != "SHA256SUMS.txt"
    )
    lines = []
    for fp in files:
        digest = hashlib.sha256(fp.read_bytes()).hexdigest()
        lines.append(f"{digest}  {fp.relative_to(directory).as_posix()}")
    (directory / "SHA256SUMS.txt").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    return len(files)


def main():
    repo_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-dir",
        default=str(repo_root / "paper" / "zenodo_v1"),
        help="Staging directory for Zenodo files",
    )
    parser.add_argument(
        "--out-zip",
        default=str(repo_root / "paper" / "zenodo_v1_catalog_package.zip"),
        help="Output Zenodo ZIP archive path",
    )
    args = parser.parse_args()

    cat_dir = repo_root / "catalog"
    master = json.loads((cat_dir / "paper1_master_grg_catalog.json").read_text(encoding="utf-8"))

    out_dir = Path(args.out_dir)
    out_zip = Path(args.out_zip)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    for fp in sorted(cat_dir.rglob("*")):
        if fp.is_file() and fp.name != "SHA256SUMS.txt":
            rel = fp.relative_to(cat_dir)
            dest = out_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(fp, dest)

    for extra in ("README.md", "CITATION.cff"):
        shutil.copy2(repo_root / extra, out_dir / extra)

    scripts_dest = out_dir / "scripts"
    scripts_dest.mkdir(parents=True, exist_ok=True)
    for script_name in ("verify_zenodo.py", "reproduce_track_c.py", "reproduce_track_c_rings.py", "reproduce_injection_recovery.py", "lobe_host_check.py", "lobe_neighbour_check.py", "literature_redshift_check.py", "tier_criteria.py", "catsouth_redshifts.py", "aligned_pairs_null.py", "make_new_tables.py"):
        src = repo_root / "scripts" / script_name
        if src.is_file():
            shutil.copy2(src, scripts_dest / script_name)

    # Supplementary sample: code, results, and input cutouts
    shutil.copytree(repo_root / "scripts" / "wide_search", out_dir / "supplementary_sample", ignore=shutil.ignore_patterns("__pycache__", "output"))

    normalize_lf(out_dir)
    n_files = write_sha256_manifest(out_dir)

    if out_zip.exists():
        out_zip.unlink()
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fp in sorted(out_dir.rglob("*")):
            if fp.is_file():
                zf.write(fp, arcname=f"zenodo_v1/{fp.relative_to(out_dir).as_posix()}")

    print(
        f"Built Zenodo package v{master['version']}: {out_zip} "
        f"({out_zip.stat().st_size:,} bytes, {n_files} files + SHA256SUMS.txt)"
    )


if __name__ == "__main__":
    main()
