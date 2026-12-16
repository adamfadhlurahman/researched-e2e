"""Generate a formal Journal Cover Letter (.docx) from kajian_config.json & highlights JSON/MD, guarded by output_guard."""

from __future__ import annotations

import argparse
import json
import pathlib
from datetime import date

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from output_guard import check_overwrite_allowed, record_output, resolve_workspace_root


def _set_font(run, font_name: str = "Times New Roman", size_pt: float = 11.0, bold: bool = False, italic: bool = False) -> None:
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)


def build_cover_letter(cfg_path: pathlib.Path, cl_path: pathlib.Path | None, out_override: pathlib.Path | None, force: bool = False) -> pathlib.Path:
    ws_root = resolve_workspace_root(None)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    cl = json.loads(cl_path.read_text(encoding="utf-8")) if (cl_path and cl_path.exists()) else {}

    out_rel = out_override or pathlib.Path(cfg.get("paths", {}).get("cover_letter_docx", "04. Output/Cover_Letter.docx"))
    out_abs = out_rel if out_rel.is_absolute() else (ws_root / out_rel)
    out_abs.parent.mkdir(parents=True, exist_ok=True)
    check_overwrite_allowed(out_abs, workspace_root=ws_root, force=force)

    lang = cfg.get("language", "en")
    font_name = cfg.get("clean_fallback", {}).get("font_family", "Times New Roman")
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Cm(2.54)

    today_str = cl.get("date") or date.today().strftime("%B %d, %Y")
    editor_name = cl.get("editor_name", "Editor-in-Chief" if lang != "id" else "Pemimpin Redaksi")
    journal_name = cl.get("journal_name", "[Target Journal Name]")
    title = cfg.get("title", "Untitled Manuscript")
    corr = next((a for a in cfg.get("authors", []) if a.get("corresponding")), (cfg.get("authors") or [{}])[0])

    for line in [today_str, "", editor_name, journal_name, ""]:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        _set_font(p.add_run(line), font_name=font_name, bold=(line == journal_name))

    salut = f"Dear {editor_name}," if lang != "id" else f"Yth. {editor_name} {journal_name},"
    p_sal = doc.add_paragraph()
    p_sal.paragraph_format.space_after = Pt(8)
    _set_font(p_sal.add_run(salut), font_name=font_name)

    opening = cl.get("opening") or (
        f"Please find enclosed our manuscript entitled \"{title}\" for consideration for publication in {journal_name}."
        if lang != "id"
        else f"Bersama surat ini kami mengajukan naskah berjudul \"{title}\" untuk dipertimbangkan publikasinya di {journal_name}."
    )
    p_open = doc.add_paragraph()
    p_open.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_open.paragraph_format.space_after = Pt(8)
    _set_font(p_open.add_run(opening), font_name=font_name)

    if cl.get("novelty_summary"):
        p_nov = doc.add_paragraph()
        p_nov.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_nov.paragraph_format.space_after = Pt(8)
        _set_font(p_nov.add_run(cl["novelty_summary"]), font_name=font_name)

    highlights = cl.get("highlights", [])
    if highlights:
        p_hh = doc.add_paragraph()
        p_hh.paragraph_format.space_after = Pt(4)
        _set_font(p_hh.add_run("Core Contributions / Highlights:" if lang != "id" else "Poin Utama & Kontribusi:"), font_name=font_name, bold=True)
        for h in highlights:
            ph = doc.add_paragraph()
            ph.paragraph_format.left_indent = Cm(0.75)
            ph.paragraph_format.first_line_indent = Cm(-0.4)
            ph.paragraph_format.space_after = Pt(3)
            _set_font(ph.add_run(f"-  {h}"), font_name=font_name)

    ethics = cl.get("ethics_attestation") or (
        "We confirm that this manuscript is original, has not been published elsewhere, and is not under simultaneous consideration by another journal. All authors have approved the manuscript and agree with its submission."
        if lang != "id"
        else "Kami menyatakan bahwa naskah ini merupakan karya asli, belum pernah dipublikasikan, dan tidak sedang diajukan secara bersamaan ke jurnal lain. Seluruh penulis telah menyetujui isi naskah beserta pengajuannya."
    )
    p_eth = doc.add_paragraph()
    p_eth.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_eth.paragraph_format.space_before = Pt(6)
    p_eth.paragraph_format.space_after = Pt(14)
    _set_font(p_eth.add_run(ethics), font_name=font_name)

    sign_lines = [
        "Sincerely," if lang != "id" else "Hormat kami,",
        "",
        corr.get("name", "[Corresponding Author]"),
        corr.get("affiliation", ""),
        f"Email: {corr['email']}" if corr.get("email") else "",
        f"ORCID: {corr['orcid']}" if corr.get("orcid") else "",
    ]
    for sl in sign_lines:
        ps = doc.add_paragraph()
        ps.paragraph_format.space_after = Pt(2)
        _set_font(ps.add_run(sl), font_name=font_name, bold=(sl == corr.get("name")))

    doc.save(str(out_abs))
    record_output(out_abs, workspace_root=ws_root, generator="build_cover_letter_docx.py")
    print(f"OK: Built Cover Letter -> {out_abs}")
    return out_abs


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Journal Cover Letter (.docx) from kajian_config.json.")
    parser.add_argument("--config", type=pathlib.Path, default=pathlib.Path("kajian_config.json"))
    parser.add_argument("--spec", type=pathlib.Path, default=pathlib.Path("03. Drafts/cover_letter.json"), help="Optional cover_letter.json overrides")
    parser.add_argument("--out", type=pathlib.Path, default=None)
    parser.add_argument("--force", action="store_true", help="Overwrite edited cover letter after confirmation")
    args = parser.parse_args()
    if not args.config.exists():
        raise SystemExit(f"[ERROR] Config file not found: {args.config}")
    build_cover_letter(args.config, args.spec, args.out, force=args.force)


if __name__ == "__main__":
    main()
