"""Inspect user-supplied LaTeX (.tex / .cls / .bst) template into template_blueprint.json."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
from datetime import datetime, timezone


def _find_main_tex(target: pathlib.Path) -> pathlib.Path | None:
    if target.is_file() and target.suffix.lower() == ".tex":
        return target
    if target.is_dir():
        tex_files = sorted(target.glob("*.tex"))
        for f in tex_files:
            txt = f.read_text(encoding="utf-8", errors="ignore")
            if "\\documentclass" in txt:
                return f
        return tex_files[0] if tex_files else None
    return None


def inspect_latex(target: pathlib.Path, language: str = "en") -> dict:
    tpl_dir = target.parent if target.is_file() else target
    main_tex = _find_main_tex(target)

    cls_files = sorted(p.name for p in tpl_dir.glob("*.cls"))
    bst_files = sorted(p.name for p in tpl_dir.glob("*.bst"))
    sty_files = sorted(p.name for p in tpl_dir.glob("*.sty"))

    docclass = "article"
    class_opts: list[str] = []
    cite_pkg = "natbib"
    cite_cmd = "\\citep"
    bib_style = "apalike"
    sections: list[str] = []
    columns = 1

    if main_tex and main_tex.exists():
        raw = main_tex.read_text(encoding="utf-8", errors="ignore")
        dc_m = re.search(r"\\documentclass(?:\[(.*?)\])?\{([^}]+)\}", raw, re.S)
        if dc_m:
            class_opts = [o.strip() for o in (dc_m.group(1) or "").split(",") if o.strip()]
            docclass = dc_m.group(2).strip()
        if any("twocolumn" in o.lower() for o in class_opts) or docclass.lower() in ("ieeetran", "acmart"):
            columns = 2
        if "biblatex" in raw:
            cite_pkg = "biblatex"
            cite_cmd = "\\parencite"
        elif "natbib" in raw or docclass.lower() in ("elsarticle", "sn-jnl"):
            cite_pkg = "natbib"
            cite_cmd = "\\citep"
        else:
            cite_pkg = "cite"
            cite_cmd = "\\cite"
        bs_m = re.search(r"\\bibliographystyle\{([^}]+)\}", raw)
        if bs_m:
            bib_style = bs_m.group(1).strip()
        elif bst_files:
            bib_style = pathlib.Path(bst_files[0]).stem
        sections = re.findall(r"\\section\*?\{([^}]+)\}", raw)[:20]

    return {
        "version": 1,
        "inspected_at": datetime.now(timezone.utc).isoformat(),
        "template_type": "latex",
        "template_path": main_tex.as_posix() if main_tex else tpl_dir.as_posix(),
        "template_dir": tpl_dir.as_posix(),
        "latex": {
            "documentclass": docclass,
            "class_options": class_opts,
            "columns": columns,
            "citation_package": cite_pkg,
            "citation_command": cite_cmd,
            "bibliographystyle": bib_style,
            "cls_files": cls_files,
            "bst_files": bst_files,
            "sty_files": sty_files,
            "detected_sections": sections,
        },
        "constraints": {
            "language": language,
            "citation_style": bib_style,
            "max_abstract_words": 250,
            "max_body_words": 8000,
            "blind_review": False,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect a user-supplied LaTeX template directory or .tex file.")
    parser.add_argument("template", type=pathlib.Path, help="Path to template .tex file or folder containing .tex/.cls/.bst")
    parser.add_argument("--out", type=pathlib.Path, default=pathlib.Path("03. Drafts/template_blueprint.json"), help="Output blueprint JSON path")
    parser.add_argument("--language", choices=["id", "en"], default="en", help="Manuscript language")
    args = parser.parse_args()

    if not args.template.exists():
        raise SystemExit(f"[ERROR] LaTeX template path not found: {args.template}")

    bp = inspect_latex(args.template, language=args.language)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(bp, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lx = bp["latex"]
    print(f"OK: Inspected LaTeX template -> {args.out}")
    print(f"    Class: {lx['documentclass']} (cols={lx['columns']}), Cite: {lx['citation_package']} ({lx['citation_command']}), BibStyle: {lx['bibliographystyle']}")


if __name__ == "__main__":
    main()
