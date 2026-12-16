"""Generate editorial Response_to_Reviewers.docx from rebuttal_matrix.json with output_guard protection."""

from __future__ import annotations

import argparse
import json
import pathlib

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

from output_guard import check_overwrite_allowed, record_output, resolve_workspace_root


def _set_font(run, font_name: str = "Calibri", size_pt: float = 10.5, bold: bool = False, italic: bool = False, hex_color: str | None = None) -> None:
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if hex_color:
        c = hex_color.lstrip("#")
        run.font.color.rgb = RGBColor(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def _style_table(tbl) -> None:
    tblPr = tbl._tbl.tblPr
    old_b = tblPr.find(qn("w:tblBorders"))
    if old_b is not None:
        tblPr.remove(old_b)
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="10" w:space="0" w:color="1E293B"/>'
            '<w:bottom w:val="single" w:sz="10" w:space="0" w:color="1E293B"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
            "</w:tblBorders>"
        )
    )


def build_rebuttal(matrix_path: pathlib.Path, out_path: pathlib.Path, force: bool = False) -> pathlib.Path:
    ws_root = resolve_workspace_root(None)
    data = json.loads(matrix_path.read_text(encoding="utf-8"))
    out_abs = out_path if out_path.is_absolute() else (ws_root / out_path)
    out_abs.parent.mkdir(parents=True, exist_ok=True)
    check_overwrite_allowed(out_abs, workspace_root=ws_root, force=force)

    lang = data.get("language", "en")
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Cm(2.2)

    p_hdr = doc.add_paragraph()
    p_hdr.paragraph_format.space_after = Pt(4)
    _set_font(
        p_hdr.add_run("RESPONSE TO REVIEWERS" if lang != "id" else "TANGGAPAN TERHADAP CATATAN REVIEWER"),
        size_pt=15.0,
        bold=True,
        hex_color="0F172A",
    )

    if data.get("manuscript_title"):
        p_mt = doc.add_paragraph()
        p_mt.paragraph_format.space_after = Pt(2)
        _set_font(p_mt.add_run(("Manuscript: " if lang != "id" else "Judul Naskah: ") + data["manuscript_title"]), size_pt=10.5, bold=True, hex_color="334155")

    if data.get("journal_name"):
        p_jn = doc.add_paragraph()
        p_jn.paragraph_format.space_after = Pt(10)
        _set_font(p_jn.add_run(("Target Venue: " if lang != "id" else "Jurnal / Forum Tujuan: ") + data["journal_name"]), size_pt=10.0, italic=True, hex_color="475569")

    if data.get("cover_note"):
        p_cv = doc.add_paragraph()
        p_cv.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_cv.paragraph_format.space_after = Pt(12)
        _set_font(p_cv.add_run(data["cover_note"]), size_pt=10.5, hex_color="1E293B")

    for group in data.get("reviewers", []):
        p_rg = doc.add_paragraph()
        p_rg.paragraph_format.space_before = Pt(10)
        p_rg.paragraph_format.space_after = Pt(6)
        p_rg.paragraph_format.keep_with_next = True
        _set_font(p_rg.add_run(group.get("reviewer_name", "Reviewer 1")), size_pt=12.5, bold=True, hex_color="0F172A")

        items = group.get("items", [])
        if not items:
            continue
        tbl = doc.add_table(rows=len(items) + 1, cols=4)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        _style_table(tbl)

        headers = (
            ["ID", "Reviewer Comment", "Author Response", "Manuscript Change & Location"]
            if lang != "id"
            else ["ID", "Catatan Reviewer", "Tanggapan Penulis", "Perubahan & Lokasi Naskah"]
        )
        widths = [Cm(1.2), Cm(5.4), Cm(6.2), Cm(3.8)]

        hdr_trPr = tbl.rows[0]._tr.get_or_add_trPr()
        hdr_trPr.append(OxmlElement("w:tblHeader"))
        hdr_trPr.append(OxmlElement("w:cantSplit"))
        for c_i, h_txt in enumerate(headers):
            cell = tbl.cell(0, c_i)
            cell.width = widths[c_i]
            cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>'))
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            _set_font(p.add_run(h_txt), size_pt=9.5, bold=True, hex_color="0F172A")

        for r_i, item in enumerate(items, 1):
            tbl.rows[r_i]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            vals = [
                item.get("id", f"R{r_i}"),
                item.get("comment", ""),
                item.get("response", ""),
                item.get("location", ""),
            ]
            for c_i, val in enumerate(vals):
                cell = tbl.cell(r_i, c_i)
                cell.width = widths[c_i]
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(4)
                _set_font(p.add_run(val), size_pt=9.5, bold=(c_i == 0), hex_color="1E293B")

    doc.save(str(out_abs))
    record_output(out_abs, workspace_root=ws_root, generator="build_rebuttal_docx.py")
    print(f"OK: Built Response to Reviewers -> {out_abs}")
    return out_abs


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Response_to_Reviewers.docx from rebuttal_matrix.json.")
    parser.add_argument("matrix", type=pathlib.Path, help="Path to rebuttal_matrix.json")
    parser.add_argument("--out", type=pathlib.Path, default=pathlib.Path("04. Output/Response_to_Reviewers.docx"))
    parser.add_argument("--force", action="store_true", help="Overwrite existing edited rebuttal DOCX after confirmation")
    args = parser.parse_args()

    if not args.matrix.exists():
        raise SystemExit(f"[ERROR] Rebuttal matrix not found: {args.matrix}")
    build_rebuttal(args.matrix, args.out, force=args.force)


if __name__ == "__main__":
    main()
