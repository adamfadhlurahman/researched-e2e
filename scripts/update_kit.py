"""Safe non-destructive updater for Kit Kajian Revamped.

Updates core skills, rules, scripts, and docs from GitHub while preserving user research files:
  - 00. Templates/
  - 00. Voice/
  - 01. Literature/
  - 02. Data & Analysis/
  - 03. Drafts/
  - 04. Output/
  - kajian_config.json, PROJECT_STATUS.md, .env, .research/, .kit_output_manifest.json
"""

from __future__ import annotations

import argparse
import io
import pathlib
import shutil
import urllib.request
import zipfile
from datetime import datetime

DEFAULT_REPO = "adamfadhlurahman/researched-e2e"
PROTECTED_PREFIXES = (
    "00. Templates/",
    "00. Voice/",
    "01. Literature/",
    "02. Data & Analysis/",
    "03. Drafts/",
    "04. Output/",
    ".research/",
    ".kit_backup_outputs/",
)
PROTECTED_FILES = {
    "kajian_config.json",
    "PROJECT_STATUS.md",
    ".env",
    ".kit_output_manifest.json",
}


def update_from_zip(zip_bytes: bytes, ws_root: pathlib.Path, dry_run: bool = False) -> tuple[int, int]:
    backup_root = ws_root / f".kit_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    updated = 0
    skipped = 0
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = [n for n in zf.namelist() if not n.endswith("/")]
        top_prefix = names[0].split("/")[0] + "/" if names and "/" in names[0] else ""
        for member in names:
            rel = member[len(top_prefix) :] if top_prefix and member.startswith(top_prefix) else member
            if not rel:
                continue
            if rel in PROTECTED_FILES or any(rel.startswith(p) for p in PROTECTED_PREFIXES):
                if (ws_root / rel).exists():
                    skipped += 1
                    continue
            dest = ws_root / rel
            if dry_run:
                print(f"  [DRY-RUN] {rel}")
                updated += 1
                continue
            if dest.exists():
                bkp = backup_root / rel
                bkp.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, bkp)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member) as src_f, open(dest, "wb") as dst_f:
                shutil.copyfileobj(src_f, dst_f)
            updated += 1
    return updated, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description="Non-destructive updater for Kit Kajian.")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repo owner/name")
    parser.add_argument("--branch", default="main", help="Git branch")
    parser.add_argument("--local-zip", type=pathlib.Path, default=None, help="Update from a local release ZIP instead of downloading from GitHub")
    parser.add_argument("--dry-run", action="store_true", help="Preview updates without writing files")
    args = parser.parse_args()

    ws_root = pathlib.Path(__file__).resolve().parent.parent
    if args.local_zip:
        zip_bytes = args.local_zip.read_bytes()
    else:
        url = f"https://github.com/{args.repo}/archive/refs/heads/{args.branch}.zip"
        print(f"Downloading latest Kit Kajian from {url} ...")
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Kit-Kajian-Updater"}), timeout=30) as resp:
                zip_bytes = resp.read()
        except Exception as exc:
            raise SystemExit(
                f"[ERROR] Could not fetch update from {url} ({exc}). "
                "Verify the repository URL with --repo <owner/repo> or pass --local-zip <archive.zip>."
            ) from exc
    updated, skipped = update_from_zip(zip_bytes, ws_root, dry_run=args.dry_run)
    print(f"OK: Updated {updated} files, preserved {skipped} user files.")


if __name__ == "__main__":
    main()
