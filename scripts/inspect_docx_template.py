"""Inspect any user-supplied .docx journal or report template into template_blueprint.json."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
from datetime import datetime, timezone

from docx import Document
from docx.oxml.ns import qn

TWIPS_PER_CM = 567.0

STYLE_ALIASES = {
    "title": ["title", "judul", "paper title", "article title", "manuscript title"],
    "subtitle": ["subtitle", "subjudul", "sub title"],
    "author": ["author", "authors", "penulis"],
    "affiliation": ["affiliation", "affiliations", "afiliasi", "institution"],
    "abstract": ["abstract", "abstrak", "abstract text", "ringkasan", "executive summary"],
    "abstract_heading": ["abstract title", "abstract heading", "judul abstrak"],
    "keywords": ["keywords", "keyword", "kata kunci", "key words"],
    "heading_1": ["heading 1", "h1", "section", "bab", "judul 1", "judul bab"],
    "heading_2": ["heading 2", "h2", "subsection", "subbab", "judul 2", "judul subbab"],
    "heading_3": ["heading 3", "h3", "subsubsection", "judul 3", "judul bagian subbab"],
    "body": ["normal", "body text", "body", "first paragraph", "text", "paragraph", "isi", "~normal"],
    "caption": ["caption", "table caption", "figure caption", "tabel", "gambar"],
    "quote": ["quote", "block text", "blockquote", "intense quote", "kutipan langsung"],
    "reference": ["bibliography", "references", "reference", "daftar pustaka", "harvard"],
}


def _twips_to_cm(val: str | int | None, default: float = 0.0) -> float:
    if val is None:
        return default
    try:
        return round(int(val) / TWIPS_PER_CM, 2)
    except (TypeError, ValueError):
        return default


def _extract_section_geometry(doc: Document) -> dict:
    sec = doc.sections[-1] if doc.sections else None
    if sec is None:
        return {
            "paper_size": "A4",
            "width_cm": 21.0,
            "height_cm": 29.7,
            "margins_cm": {"top": 2.54, "bottom": 2.54, "left": 2.54, "right": 2.54},
            "columns": 1,
            "column_spacing_cm": 0.0,
            "content_width_cm": 15.92,
            "has_header": False,
            "has_footer": False,
        }

    w_cm = round(sec.page_width.cm, 2)
    h_cm = round(sec.page_height.cm, 2)
    if 20.5 <= w_cm <= 21.5 and 29.2 <= h_cm <= 30.2:
        paper_size = "A4"
    elif 21.1 <= w_cm <= 22.1 and 27.4 <= h_cm <= 28.4:
        paper_size = "Letter"
    else:
        paper_size = "Custom"

    top_cm = round(sec.top_margin.cm, 2)
    bot_cm = round(sec.bottom_margin.cm, 2)
    left_cm = round(sec.left_margin.cm, 2)
    right_cm = round(sec.right_margin.cm, 2)

    cols_el = sec._sectPr.find(qn("w:cols"))
    num_cols = 1
    col_space_cm = 0.0
    if cols_el is not None:
        num_cols = int(cols_el.get(qn("w:num")) or 1)
        col_space_cm = _twips_to_cm(cols_el.get(qn("w:space")), 1.27 if num_cols > 1 else 0.0)

    usable_w = max(4.0, w_cm - left_cm - right_cm)
    col_w = round((usable_w - max(0, num_cols - 1) * col_space_cm) / max(1, num_cols), 2)

    has_hdr = any(p.text.strip() or p._p.xpath(".//w:drawing") for p in sec.header.paragraphs) or bool(sec.header.tables)
    has_ftr = any(p.text.strip() or p._p.xpath(".//w:fldSimple|.//w:instrText") for p in sec.footer.paragraphs) or bool(sec.footer.tables)

    if len(doc.sections) > 1:
        fcols_el = doc.sections[0]._sectPr.find(qn("w:cols"))
        front_cols = int(fcols_el.get(qn("w:num")) or 1) if fcols_el is not None else 1
    else:
        front_cols = num_cols

    return {
        "paper_size": paper_size,
        "width_cm": w_cm,
        "height_cm": h_cm,
        "margins_cm": {"top": top_cm, "bottom": bot_cm, "left": left_cm, "right": right_cm},
        "columns": num_cols,
        "frontmatter_columns": front_cols,
        "section_count": len(doc.sections),
        "column_spacing_cm": col_space_cm,
        "usable_page_width_cm": round(usable_w, 2),
        "content_width_cm": col_w,
        "has_header": has_hdr,
        "has_footer": has_ftr,
    }


def _extract_styles(doc: Document) -> tuple[dict, dict]:
    styles_info: dict[str, dict] = {}
    lower_lookup: dict[str, str] = {}

    for st in doc.styles:
        if getattr(st, "type", None) is None or st.type.name != "PARAGRAPH":
            continue
        name = st.name
        lower_lookup[name.strip().lower()] = name
        font = st.font
        pf = st.paragraph_format
        size_pt = round(font.size.pt, 1) if font.size else None
        styles_info[name] = {
            "base_style": st.base_style.name if st.base_style else None,
            "font_name": font.name,
            "size_pt": size_pt,
            "bold": font.bold,
            "italic": font.italic,
            "alignment": pf.alignment.name if pf.alignment else None,
            "line_spacing": pf.line_spacing if isinstance(pf.line_spacing, (int, float)) else None,
            "space_before_pt": round(pf.space_before.pt, 1) if pf.space_before else None,
            "space_after_pt": round(pf.space_after.pt, 1) if pf.space_after else None,
            "first_line_indent_cm": round(pf.first_line_indent.cm, 2) if pf.first_line_indent else None,
        }

    style_map: dict[str, str] = {}
    for role, aliases in STYLE_ALIASES.items():
        for alias in aliases:
            if alias in lower_lookup:
                style_map[role] = lower_lookup[alias]
                break
        if role not in style_map:
            for st_lower, orig_name in lower_lookup.items():
                if any(st_lower.startswith(alias) for alias in aliases):
                    style_map[role] = orig_name
                    break

    if "body" not in style_map and "Normal" in styles_info:
        style_map["body"] = "Normal"
    if "heading_1" not in style_map and "Heading 1" in styles_info:
        style_map["heading_1"] = "Heading 1"
    if "heading_2" not in style_map and "Heading 2" in styles_info:
        style_map["heading_2"] = "Heading 2"
    if "heading_3" not in style_map and "Heading 3" in styles_info:
        style_map["heading_3"] = "Heading 3"

    heading_auto_numbered: dict[str, bool] = {}
    for role in ("heading_1", "heading_2", "heading_3"):
        st_name = style_map.get(role)
        has_num = False
        if st_name and st_name in doc.styles:
            st_el = doc.styles[st_name]._element
            ppr = st_el.find(qn("w:pPr"))
            if ppr is not None and ppr.find(qn("w:numPr")) is not None:
                has_num = True
        heading_auto_numbered[role] = has_num

    return style_map, styles_info, heading_auto_numbered


def _detect_preview_and_slots(doc: Document) -> tuple[list[dict], dict]:
    preview: list[dict] = []
    detected_slots: dict[str, int] = {}
    slot_patterns = {
        "abstract": re.compile(r"^\s*(?:abstract|abstrak|ringkasan)\b", re.I),
        "keywords": re.compile(r"^\s*(?:keywords?|kata kunci|jel classification)\b", re.I),
        "introduction": re.compile(r"^\s*(?:\d+\.?\s*)?(?:introduction|pendahuluan|background)\b", re.I),
        "methods": re.compile(r"^\s*(?:\d+\.?\s*)?(?:methods?|methodology|metode|data and empirical)\b", re.I),
        "results": re.compile(r"^\s*(?:\d+\.?\s*)?(?:results?|findings?|hasil|pembahasan)\b", re.I),
        "discussion": re.compile(r"^\s*(?:\d+\.?\s*)?(?:discussion|diskusi)\b", re.I),
        "conclusion": re.compile(r"^\s*(?:\d+\.?\s*)?(?:conclusion|simpulan|kesimpulan)\b", re.I),
        "references": re.compile(r"^\s*(?:\d+\.?\s*)?(?:references|bibliography|daftar pustaka)\b", re.I),
    }

    for idx, p in enumerate(doc.paragraphs):
        txt = re.sub(r"\s+", " ", p.text).strip()
        if not txt:
            continue
        if len(preview) < 40:
            preview.append(
                {
                    "index": idx,
                    "style": p.style.name if p.style else "Normal",
                    "text": txt[:140],
                }
            )
        for slot, pat in slot_patterns.items():
            if slot not in detected_slots and pat.match(txt) and len(txt) < 90:
                detected_slots[slot] = idx

    return preview, detected_slots


def inspect_docx(template_path: pathlib.Path, language: str = "auto", citation_style: str = "APA 7th") -> dict:
    doc = Document(str(template_path))
    geom = _extract_section_geometry(doc)
    style_map, styles_info, heading_auto_numbered = _extract_styles(doc)
    preview, slots = _detect_preview_and_slots(doc)

    joined_sample = " ".join(item["text"] for item in preview).lower()
    inferred_lang = language
    if inferred_lang == "auto":
        id_hits = sum(w in joined_sample for w in ("abstrak", "pendahuluan", "kata kunci", "metode", "simpulan", "daftar pustaka"))
        inferred_lang = "id" if id_hits >= 2 else "en"

    return {
        "version": 1,
        "inspected_at": datetime.now(timezone.utc).isoformat(),
        "template_type": "docx",
        "template_path": template_path.as_posix(),
        "page": geom,
        "style_map": style_map,
        "heading_auto_numbered": heading_auto_numbered,
        "detected_slots": slots,
        "clone_options": {
            "keep_preamble_paragraphs": 0,
            "preserve_headers_footers": True,
            "preserve_columns": geom["columns"] > 1,
        },
        "constraints": {
            "language": inferred_lang,
            "citation_style": citation_style,
            "max_abstract_words": 250,
            "max_body_words": 8000,
            "blind_review": False,
            "required_declarations": ["Funding", "Conflict of Interest", "Data Availability"],
        },
        "paragraphs_preview": preview,
        "styles_catalog": styles_info,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect a user-supplied .docx template into template_blueprint.json.")
    parser.add_argument("template", type=pathlib.Path, help="Path to user template (.docx)")
    parser.add_argument("--out", type=pathlib.Path, default=pathlib.Path("03. Drafts/template_blueprint.json"), help="Output blueprint JSON path")
    parser.add_argument("--language", choices=["auto", "id", "en"], default="auto", help="Manuscript language override")
    parser.add_argument("--citation-style", default="APA 7th", help="Target citation style (e.g. APA 7th, IEEE, Chicago, Harvard, Vancouver)")
    args = parser.parse_args()

    if not args.template.exists():
        raise SystemExit(f"[ERROR] Template file not found: {args.template}")

    blueprint = inspect_docx(args.template, language=args.language, citation_style=args.citation_style)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(blueprint, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    pg = blueprint["page"]
    print(f"OK: Inspected DOCX template -> {args.out}")
    print(
        f"    Page: {pg['paper_size']} ({pg['width_cm']}x{pg['height_cm']} cm), "
        f"Cols: {pg['columns']} (content width {pg['content_width_cm']} cm), "
        f"Lang: {blueprint['constraints']['language']}"
    )
    print(f"    Mapped styles: {blueprint['style_map']}")


if __name__ == "__main__":
    main()
