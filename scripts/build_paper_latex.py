"""Build journal-ready LaTeX (.tex + references.bib + optional Overleaf .zip / PDF) from Kajian drafts.

Supports cloning preamble/class settings from user-supplied .tex/.cls/.bst bundles in 00. Templates/
or clean IEEE/article/Elsevier-compatible IMRaD output when no LaTeX template is present.
Guarded by scripts/output_guard.py against silent overwrites of manual .tex edits.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import subprocess
import zipfile

from output_guard import check_overwrite_allowed, record_output, resolve_workspace_root


def _tex_escape(txt: str) -> str:
    rep = {
        "&": "\\&",
        "%": "\\%",
        "#": "\\#",
        "_": "\\_",
    }
    for k, v in rep.items():
        txt = txt.replace(k, v)
    return txt


def _md_inline_to_tex(txt: str, specs: dict | None = None, cite_cmd: str = "\\citep") -> str:
    # Convert and hold citation tokens so underscores inside BibTeX keys are never escaped
    cit_spans: list[str] = []
    if specs:
        pat = "|".join(re.escape(k) for k in sorted(specs, key=lambda x: -len(x)))
        if pat:
            def _rep_cit(m):
                sp = specs[m.group(0)]
                keys = [t[0] for t in sp[1]]
                cit_spans.append(f"{cite_cmd}{{{', '.join(keys)}}}")
                return f"@@CIT{len(cit_spans) - 1}@@"
            txt = re.sub(pat, _rep_cit, txt)

    # Protect inline math before escaping
    math_spans: list[str] = []
    def _hold_math(m):
        math_spans.append(m.group(0))
        return f"@@MATH{len(math_spans) - 1}@@"

    txt = re.sub(r"\$[^$]+\$|\\\(.+?\\\)", _hold_math, txt)
    txt = _tex_escape(txt)
    txt = re.sub(r"\*\*([^*]+)\*\*", r"\\textbf{\1}", txt)
    txt = re.sub(r"\*([^*]+)\*", r"\\textit{\1}", txt)
    txt = re.sub(r"`([^`]+)`", r"\\texttt{\1}", txt)
    for idx, m_str in enumerate(math_spans):
        txt = txt.replace(f"@@MATH{idx}@@", m_str)
    for idx, c_str in enumerate(cit_spans):
        txt = txt.replace(f"@@CIT{idx}@@", c_str)
    return txt


def _md_to_latex_body(raw_md: str, cfg: dict, specs: dict, cite_cmd: str, ws_root: pathlib.Path, out_dir: pathlib.Path) -> str:
    body = re.sub(r"^---\n.*?\n---\n+", "", raw_md, flags=re.S)
    lines = body.splitlines()
    out: list[str] = []
    fig_map = cfg.get("paths", {}).get("figures", {})
    i = 0
    in_code = False

    while i < len(lines):
        s = lines[i].strip()
        if not s:
            out.append("")
            i += 1
            continue
        if s.startswith("```"):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            i += 1
            continue

        if s.startswith("#### "):
            out.append(f"\\subsubsection{{{_md_inline_to_tex(s[5:].strip(), specs, cite_cmd)}}}")
            i += 1
            continue
        if s.startswith("### "):
            out.append(f"\\subsection{{{_md_inline_to_tex(s[4:].strip(), specs, cite_cmd)}}}")
            i += 1
            continue
        if s.startswith("## ") or s.startswith("# "):
            title_h = s[3:].strip() if s.startswith("## ") else s[2:].strip()
            out.append(f"\\section{{{_md_inline_to_tex(title_h, specs, cite_cmd)}}}")
            i += 1
            continue

        if s.startswith("> "):
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("\\begin{quote}")
            out.append(_md_inline_to_tex(" ".join(q), specs, cite_cmd))
            out.append("\\end{quote}")
            continue

        eq_m = re.match(r"^\$\$(.+?)\$\$\s*(?:\(([^)]+)\))?$", s)
        if eq_m:
            out.append("\\begin{equation}")
            out.append(eq_m.group(1).strip())
            if eq_m.group(2):
                lbl = re.sub(r"[^a-zA-Z0-9_]", "_", eq_m.group(2).strip())
                out.append(f"\\label{{eq:{lbl}}}")
            out.append("\\end{equation}")
            i += 1
            continue

        tbl_cap_m = re.match(r"^(?:Table|Tabel)\s+([0-9IVX]+(?:[.\-]\d+)?)[:.\s]+(.*)$", s, re.I)
        if tbl_cap_m:
            caption_txt = _md_inline_to_tex(tbl_cap_m.group(2).strip(), specs, cite_cmd)
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            if i < len(lines) and lines[i].strip().startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rs = lines[i].strip()
                    if re.fullmatch(r"\|[\s:\-|]+\|", rs):
                        i += 1
                        continue
                    rows.append([c.strip() for c in re.split(r"(?<!\\)\|", rs.strip("|"))])
                    i += 1
                if rows:
                    ncols = len(rows[0])
                    col_spec = "l" + ("c" * (ncols - 1))
                    out.append("\\begin{table}[htbp]")
                    out.append("\\centering")
                    out.append(f"\\caption{{{caption_txt}}}")
                    out.append(f"\\begin{{tabular}}{{{col_spec}}}")
                    out.append("\\toprule")
                    out.append(" & ".join(_md_inline_to_tex(c, specs, cite_cmd) for c in rows[0]) + " \\\\")
                    out.append("\\midrule")
                    for r in rows[1:]:
                        out.append(" & ".join(_md_inline_to_tex(c, specs, cite_cmd) for c in r) + " \\\\")
                    out.append("\\bottomrule")
                    out.append("\\end{tabular}")
                    out.append("\\end{table}")
            continue

        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rs = lines[i].strip()
                if re.fullmatch(r"\|[\s:\-|]+\|", rs):
                    i += 1
                    continue
                rows.append([c.strip() for c in re.split(r"(?<!\\)\|", rs.strip("|"))])
                i += 1
            if rows:
                ncols = len(rows[0])
                out.append("\\begin{table}[htbp]")
                out.append("\\centering")
                out.append(f"\\begin{{tabular}}{{{'l' + 'c' * (ncols - 1)}}}")
                out.append("\\toprule")
                out.append(" & ".join(_md_inline_to_tex(c, specs, cite_cmd) for c in rows[0]) + " \\\\")
                out.append("\\midrule")
                for r in rows[1:]:
                    out.append(" & ".join(_md_inline_to_tex(c, specs, cite_cmd) for c in r) + " \\\\")
                out.append("\\bottomrule")
                out.append("\\end{tabular}")
                out.append("\\end{table}")
            continue

        img_m = re.match(r"^!\[(.*?)\]\((.+?)\)$", s)
        if img_m:
            src_img = ws_root / img_m.group(2)
            if src_img.exists():
                fig_dir = out_dir / "figures"
                fig_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_img, fig_dir / src_img.name)
                out.append("\\begin{figure}[htbp]")
                out.append("\\centering")
                out.append(f"\\includegraphics[width=0.92\\linewidth]{{figures/{src_img.name}}}")
                if img_m.group(1).strip():
                    out.append(f"\\caption{{{_md_inline_to_tex(img_m.group(1).strip(), specs, cite_cmd)}}}")
                out.append("\\end{figure}")
            i += 1
            continue

        if s.startswith("- "):
            out.append("\\begin{itemize}")
            while i < len(lines) and lines[i].strip().startswith("- "):
                out.append(f"  \\item {_md_inline_to_tex(lines[i].strip()[2:].strip(), specs, cite_cmd)}")
                i += 1
            out.append("\\end{itemize}")
            continue

        out.append(_md_inline_to_tex(s, specs, cite_cmd))
        i += 1

    return "\n".join(out)


def _zotero_items_to_bib(zmap: dict) -> str:
    entries: list[str] = []
    for key, item in zmap.get("items", {}).items():
        itype = item.get("type", "article-journal")
        btype = "article" if "article" in itype else "book" if "book" in itype else "misc"
        authors = []
        if item.get("author"):
            for a in item["author"]:
                if a.get("literal"):
                    authors.append(f"{{{a['literal']}}}")
                else:
                    authors.append(f"{a.get('family', '')}, {a.get('given', '')}".strip(", "))
        else:
            for c in item.get("creators", []):
                if c.get("name"):
                    authors.append(f"{{{c['name']}}}")
                else:
                    authors.append(f"{c.get('lastName', '')}, {c.get('firstName', '')}".strip(", "))
        dp = item.get("issued", {}).get("date-parts", [[]])
        if isinstance(dp, list) and dp and isinstance(dp[0], list) and dp[0]:
            year = str(dp[0][0])[:4]
        else:
            ym = re.search(r"(?:19|20)\d{2}", str(item.get("issued", {}).get("literal") or item.get("date") or ""))
            year = ym.group(0) if ym else ""
        journal = item.get("container-title") or item.get("publicationTitle") or ""
        pages = (item.get("page") or item.get("pages") or "").replace("-", "--")
        fields = [
            f"  author = {{{' and '.join(authors)}}}" if authors else None,
            f"  title = {{{item.get('title', key)}}}",
            f"  year = {{{year}}}" if year else None,
            f"  journal = {{{journal}}}" if journal else None,
            f"  publisher = {{{item['publisher']}}}" if item.get("publisher") and not journal else None,
            f"  volume = {{{item['volume']}}}" if item.get("volume") else None,
            f"  number = {{{item['issue']}}}" if item.get("issue") else None,
            f"  pages = {{{pages}}}" if pages else None,
            f"  doi = {{{item['DOI']}}}" if item.get("DOI") else None,
        ]
        entries.append(f"@{btype}{{{key},\n" + ",\n".join(f for f in fields if f) + "\n}")
    return "\n\n".join(entries)


def build_latex(cfg_path: pathlib.Path, blueprint_path: pathlib.Path | None, out_override: pathlib.Path | None, force: bool, compile_pdf: bool) -> pathlib.Path:
    ws_root = resolve_workspace_root(cfg_path.parent)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    bp = json.loads(blueprint_path.read_text(encoding="utf-8")) if (blueprint_path and blueprint_path.exists()) else {}

    lx = bp.get("latex", {})
    docclass = lx.get("documentclass", "article")
    cls_opts = ",".join(lx.get("class_options", ["11pt", "a4paper"]))
    cite_cmd = lx.get("citation_command", "\\citep")
    bib_style = lx.get("bibliographystyle", "apalike")
    cite_pkg = lx.get("citation_package", "natbib")

    out_rel = out_override or pathlib.Path(cfg.get("paths", {}).get("output_latex", "04. Output/latex/manuscript.tex"))
    out_path = out_rel if out_rel.is_absolute() else (ws_root / out_rel)
    out_dir = out_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    check_overwrite_allowed(out_path, workspace_root=ws_root, force=force)

    # Copy .cls / .bst / .sty companion files if blueprint points to a LaTeX template folder
    tpl_dir_str = bp.get("template_dir")
    if tpl_dir_str and (ws_root / tpl_dir_str).exists():
        tpl_dir = ws_root / tpl_dir_str
        for ext in ("*.cls", "*.bst", "*.sty"):
            for companion in tpl_dir.glob(ext):
                shutil.copy2(companion, out_dir / companion.name)

    zmap_rel = cfg.get("paths", {}).get("zotero_map", "01. Literature/zotero_map.json")
    specs_rel = cfg.get("paths", {}).get("citation_specs", "03. Drafts/citation_specs.json")
    zmap = json.loads((ws_root / zmap_rel).read_text(encoding="utf-8")) if (ws_root / zmap_rel).exists() else {}
    specs_list = json.loads((ws_root / specs_rel).read_text(encoding="utf-8")) if (ws_root / specs_rel).exists() else []
    specs = {sp[0]: sp for sp in specs_list}

    blind_review = bool(cfg.get("blind_review", False))
    lang = cfg.get("language", "en")

    authors_tex = "Anonymous Author(s)"
    if not blind_review and cfg.get("authors"):
        authors_tex = " \\and ".join(
            f"{_tex_escape(a.get('name', ''))}\\\\\\small {_tex_escape(a.get('affiliation', ''))}"
            for a in cfg["authors"]
        )

    abs_txt = cfg.get("abstract", "").strip()
    if not abs_txt and cfg.get("paths", {}).get("abstract_md"):
        af = ws_root / cfg["paths"]["abstract_md"]
        if af.exists():
            abs_txt = re.sub(r"^---\n.*?\n---\n+", "", af.read_text(encoding="utf-8"), flags=re.S).strip()

    sec_files = cfg.get("paths", {}).get("sections", [])
    if not sec_files and cfg.get("paths", {}).get("manuscript_md"):
        sec_files = [cfg["paths"]["manuscript_md"]]
    body_chunks = []
    for rel_md in sec_files:
        mp = ws_root / rel_md
        if mp.exists():
            body_chunks.append(_md_to_latex_body(mp.read_text(encoding="utf-8"), cfg, specs, cite_cmd, ws_root, out_dir))

    pkg_lines = [
        "\\usepackage[utf8]{inputenc}",
        "\\usepackage[T1]{fontenc}",
        "\\usepackage{amsmath,amssymb}",
        "\\usepackage{booktabs}",
        "\\usepackage{graphicx}",
        "\\usepackage[hidelinks]{hyperref}",
    ]
    if cite_pkg == "biblatex":
        pkg_lines.append("\\usepackage[style=apa,backend=biber]{biblatex}")
        pkg_lines.append("\\addbibresource{references.bib}")
    elif cite_pkg == "natbib":
        pkg_lines.append("\\usepackage[round]{natbib}")

    kws = "; ".join(cfg.get("keywords", []))
    jels = ", ".join(cfg.get("jel_codes", []))
    kw_line = f"\n\\textbf{{{'Kata Kunci' if lang == 'id' else 'Keywords'}:}} {_tex_escape(kws)}\n" if kws else ""
    if jels:
        kw_line += f"\\textbf{{JEL Classification:}} {_tex_escape(jels)}\n"

    abs_block = [
        "\\begin{abstract}",
        _md_inline_to_tex(abs_txt, specs, cite_cmd) if abs_txt else "% Add abstract here.",
        "\\end{abstract}",
        kw_line,
    ]

    dc_low = docclass.lower()
    if dc_low in ("elsarticle", "acmart", "revtex4-2", "revtex4-1"):
        front_block = (
            ["\\begin{frontmatter}", *abs_block, "\\end{frontmatter}"]
            if dc_low == "elsarticle"
            else [*abs_block, "\\maketitle"]
        )
        tex_parts = [
            f"\\documentclass[{cls_opts}]{{{docclass}}}" if cls_opts else f"\\documentclass{{{docclass}}}",
            *pkg_lines,
            "",
            f"\\title{{{_tex_escape(cfg.get('title', 'Untitled Research Paper'))}}}",
            f"\\author{{{authors_tex}}}",
            "\\date{}",
            "",
            "\\begin{document}",
            *front_block,
            "\n\n".join(body_chunks),
            "",
        ]
    else:
        tex_parts = [
            f"\\documentclass[{cls_opts}]{{{docclass}}}" if cls_opts else f"\\documentclass{{{docclass}}}",
            *pkg_lines,
            "",
            f"\\title{{{_tex_escape(cfg.get('title', 'Untitled Research Paper'))}}}",
            f"\\author{{{authors_tex}}}",
            "\\date{}",
            "",
            "\\begin{document}",
            "\\maketitle",
            "",
            *abs_block,
            "\n\n".join(body_chunks),
            "",
        ]

    if zmap.get("items"):
        (out_dir / "references.bib").write_text(_zotero_items_to_bib(zmap) + "\n", encoding="utf-8")
        if cite_pkg == "biblatex":
            tex_parts.append("\\printbibliography")
        else:
            tex_parts.append(f"\\bibliographystyle{{{bib_style}}}")
            tex_parts.append("\\bibliography{references}")

    tex_parts.append("\\end{document}\n")
    out_path.write_text("\n".join(tex_parts), encoding="utf-8")
    record_output(out_path, workspace_root=ws_root, generator="build_paper_latex.py")

    # Package Overleaf-ready zip bundle alongside .tex
    zip_path = out_dir / f"{out_path.stem}_overleaf_bundle.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for item in out_dir.rglob("*"):
            if item.is_file() and item != zip_path and item.suffix.lower() not in (".aux", ".log", ".out", ".bbl", ".blg"):
                zf.write(item, arcname=item.relative_to(out_dir).as_posix())

    if compile_pdf and shutil.which("pdflatex"):
        subprocess.run(["pdflatex", "-interaction=nonstopmode", out_path.name], cwd=str(out_dir), check=False)
        if shutil.which("bibtex") and cite_pkg != "biblatex" and (out_dir / "references.bib").exists():
            subprocess.run(["bibtex", out_path.stem], cwd=str(out_dir), check=False)
        subprocess.run(["pdflatex", "-interaction=nonstopmode", out_path.name], cwd=str(out_dir), check=False)

    print(f"OK: Built LaTeX bundle -> {out_path} (+ {zip_path.name})")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build LaTeX .tex + references.bib + Overleaf bundle from Kit Kajian drafts.")
    parser.add_argument("--config", type=pathlib.Path, default=pathlib.Path("kajian_config.json"))
    parser.add_argument("--blueprint", type=pathlib.Path, default=pathlib.Path("03. Drafts/template_blueprint.json"))
    parser.add_argument("--out", type=pathlib.Path, default=None)
    parser.add_argument("--force", action="store_true", help="Overwrite existing manually edited .tex file after confirmation")
    parser.add_argument("--compile-pdf", action="store_true", help="Compile PDF automatically if pdflatex is installed")
    args = parser.parse_args()

    if not args.config.exists():
        raise SystemExit(f"[ERROR] Config file not found: {args.config}")

    build_latex(args.config, args.blueprint, args.out, args.force, args.compile_pdf)


if __name__ == "__main__":
    main()
