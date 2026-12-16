"""Template-agnostic OOXML verifier for built manuscript .docx files."""

from __future__ import annotations

import argparse
import json
import pathlib
import re

from docx import Document
from docx.oxml.ns import qn


def verify_paper_docx(docx_path: pathlib.Path, blueprint_path: pathlib.Path | None = None) -> int:
    if not docx_path.exists():
        print(f"[FAIL] File not found: {docx_path}")
        return 1

    doc = Document(str(docx_path))
    bp = json.loads(blueprint_path.read_text(encoding="utf-8")) if (blueprint_path and blueprint_path.exists()) else {}

    full_text = "\n".join(p.text for p in doc.paragraphs)
    words = len(re.findall(r"\S+", full_text))
    zotero_fields = sum(1 for el in doc._element.body.iter(qn("w:instrText")) if "ZOTERO_ITEM" in (el.text or ""))
    em_dashes = full_text.count("\u2014")
    placeholders = re.findall(r"(\[VERIFY\]|Lorem ipsum|TODO:|TBD|<[A-Z_]{3,}>|Instructions for Authors)", full_text, re.I)

    issues = 0
    print(f"=== PAPER DOCX VERIFICATION: {docx_path.name} ===")
    print(f"  Paragraphs       : {len(doc.paragraphs)}")
    print(f"  Tables           : {len(doc.tables)}")
    print(f"  Body Word Count  : {words}")
    print(f"  Zotero XML Fields: {zotero_fields}")
    print(f"  Em-dashes U+2014 : {em_dashes}")

    if bp:
        max_body = bp.get("constraints", {}).get("max_body_words")
        if max_body and words > max_body:
            print(f"  [WARN] Word count ({words}) exceeds template budget ({max_body})")
        target_cols = bp.get("page", {}).get("columns")
        if target_cols and doc.sections:
            cols_el = doc.sections[-1]._sectPr.find(qn("w:cols"))
            actual_cols = int(cols_el.get(qn("w:num")) or 1) if cols_el is not None else 1
            if actual_cols != target_cols:
                print(f"  [FAIL] Column count mismatch: expected {target_cols}, got {actual_cols}")
                issues += 1

    if placeholders:
        print(f"  [FAIL] Placeholder strings detected: {sorted(set(placeholders))[:10]}")
        issues += len(placeholders)

    if len(doc.paragraphs) < 5 or words < 50:
        print("  [WARN] Document appears nearly empty.")

    print(f"STATUS: {'PASS' if issues == 0 else f'FAIL ({issues} issue(s))'}")
    return 1 if issues else 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify built manuscript .docx against template_blueprint.json & hygiene rules.")
    parser.add_argument("docx", type=pathlib.Path, help="Path to manuscript .docx")
    parser.add_argument("--blueprint", type=pathlib.Path, default=pathlib.Path("03. Drafts/template_blueprint.json"))
    args = parser.parse_args()
    raise SystemExit(verify_paper_docx(args.docx, args.blueprint))


if __name__ == "__main__":
    main()
