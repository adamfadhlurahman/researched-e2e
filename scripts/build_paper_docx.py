"""Universal template-driven DOCX builder for Kit Kajian.

Supports two modes:
  - clone: opens the researcher's own .docx template, preserves headers/footers,
    margins, column geometry, and Word styles, clears sample placeholder copy,
    and injects structured academic sections, Booktabs tables sized to column
    width, 300 DPI figures, numbered equations, and native Zotero CSL XML fields.
  - clean_imrad: generates a clean publication-grade manuscript from scratch
    when no .docx template is supplied yet.

Protected by scripts/output_guard.py against silent overwrites of manual edits.
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import random
import re
from html.parser import HTMLParser

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt

from output_guard import check_overwrite_allowed, record_output, resolve_workspace_root

XSD_PPR_ORDER = (
    "pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl",
    "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens",
    "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE",
    "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind",
    "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection",
    "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
    "sectPr", "pPrChange",
)
XSD_TBLPR_ORDER = (
    "tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
    "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
    "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription",
    "tblPrChange",
)


def _gen_cit_id() -> str:
    return "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=8))


def _insert_xsd_order(parent, child, order_tuple) -> None:
    tag = child.tag.split("}")[-1]
    if tag not in order_tuple:
        parent.append(child)
        return
    idx = order_tuple.index(tag)
    for existing in list(parent):
        etag = existing.tag.split("}")[-1]
        if etag in order_tuple and order_tuple.index(etag) > idx:
            parent.insert(list(parent).index(existing), child)
            return
    parent.append(child)


def _set_run_font(run, font_name: str | None = None, size_pt: float | None = None, bold: bool | None = None, italic: bool | None = None) -> None:
    if font_name:
        run.font.name = font_name
        rPr = run._r.get_or_add_rPr()
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.insert(0, rFonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rFonts.set(qn(attr), font_name)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def _set_borderless_table(tbl) -> None:
    tblPr = tbl._tbl.tblPr
    old_b = tblPr.find(qn("w:tblBorders"))
    if old_b is not None:
        tblPr.remove(old_b)
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    _insert_xsd_order(tblPr, tblBorders, XSD_TBLPR_ORDER)


def _add_fld_char(paragraph, fld_type: str, font_name: str | None = None, size_pt: float | None = None) -> None:
    r = paragraph.add_run()
    _set_run_font(r, font_name=font_name, size_pt=size_pt)
    r._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="{fld_type}"/>'))


def _add_instr_text(paragraph, instr_str: str, font_name: str | None = None, size_pt: float | None = None) -> None:
    r = paragraph.add_run()
    _set_run_font(r, font_name=font_name, size_pt=size_pt)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instr_str
    r._r.append(instr)


def _add_field(paragraph, instr_str: str, placeholder_text: str = "", font_name: str | None = None, size_pt: float | None = None) -> None:
    _add_fld_char(paragraph, "begin", font_name=font_name, size_pt=size_pt)
    _add_instr_text(paragraph, instr_str, font_name=font_name, size_pt=size_pt)
    _add_fld_char(paragraph, "separate", font_name=font_name, size_pt=size_pt)
    if placeholder_text:
        _set_run_font(paragraph.add_run(placeholder_text), font_name=font_name, size_pt=size_pt)
    _add_fld_char(paragraph, "end", font_name=font_name, size_pt=size_pt)


def _append_markdown_runs(paragraph, text: str, font_name: str | None = None, size_pt: float | None = None, base_bold: bool | None = None, base_italic: bool | None = None) -> None:
    toks = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", text)
    for tok in toks:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            _set_run_font(paragraph.add_run(tok[2:-2]), font_name=font_name, size_pt=size_pt, bold=True, italic=base_italic)
        elif tok.startswith("*") and tok.endswith("*"):
            _set_run_font(paragraph.add_run(tok[1:-1]), font_name=font_name, size_pt=size_pt, bold=base_bold, italic=True)
        elif tok.startswith("`") and tok.endswith("`"):
            _set_run_font(paragraph.add_run(tok[1:-1]), font_name=font_name, size_pt=size_pt, bold=base_bold, italic=base_italic)
        else:
            _set_run_font(paragraph.add_run(tok), font_name=font_name, size_pt=size_pt, bold=base_bold, italic=base_italic)


class CitationEngine:
    def __init__(self, zmap: dict, specs_list: list, provider: str = "zotero"):
        self.zmap = zmap or {}
        self.provider = (provider or "zotero").strip().lower()
        self.specs = {sp[0]: sp for sp in (specs_list or [])}
        self.emitted_keys: list[str] = []
        if self.specs:
            pat = "|".join(re.escape(k) for k in sorted(self.specs, key=lambda x: -len(x)))
            self.regex = re.compile(pat)
        else:
            self.regex = None

    def build_csl_payload(self, display_text: str, item_tuples: list) -> dict:
        citation_items = []
        prefix = self.zmap.get("user_uri_prefix", "http://zotero.org/users/0/items/")
        items = self.zmap.get("items", {})
        for idx, tup in enumerate(item_tuples, 1):
            key, locator, label, suppress_author = tup
            entry = {
                "id": idx,
                "uris": [f"{prefix}{key}"],
                "itemData": items.get(key, {"id": key, "title": key}),
            }
            if locator:
                entry["locator"] = locator
                entry["label"] = label or "page"
            if suppress_author:
                entry["suppress-author"] = True
            citation_items.append(entry)
            if key not in self.emitted_keys:
                self.emitted_keys.append(key)
        return {
            "citationID": _gen_cit_id(),
            "properties": {
                "formattedCitation": display_text,
                "plainCitation": display_text,
                "noteIndex": 0,
            },
            "citationItems": citation_items,
            "schema": self.zmap.get("csl_schema", "https://github.com/citation-style-language/schema/raw/master/csl-citation.json"),
        }

    def append_rich_line(self, paragraph, text: str, font_name: str | None = None, size_pt: float | None = None, base_bold: bool | None = None, base_italic: bool | None = None) -> None:
        if self.regex is None:
            _append_markdown_runs(paragraph, text, font_name=font_name, size_pt=size_pt, base_bold=base_bold, base_italic=base_italic)
            return
        pos = 0
        for m in self.regex.finditer(text):
            if m.start() > pos:
                _append_markdown_runs(paragraph, text[pos : m.start()], font_name=font_name, size_pt=size_pt, base_bold=base_bold, base_italic=base_italic)
            matched = m.group(0)
            spec = self.specs[matched]
            if len(spec) == 2:
                _, item_tuples = spec
                prefix, field_display = "", matched
            else:
                _, item_tuples, prefix, field_display = spec
            if prefix:
                _set_run_font(paragraph.add_run(prefix), font_name=font_name, size_pt=size_pt, bold=base_bold, italic=base_italic)
            if self.provider in ("mendeley", "static"):
                for tup in item_tuples:
                    if tup[0] not in self.emitted_keys:
                        self.emitted_keys.append(tup[0])
                _set_run_font(paragraph.add_run(field_display), font_name=font_name, size_pt=size_pt, bold=base_bold, italic=base_italic)
            else:
                payload = self.build_csl_payload(field_display, item_tuples)
                _add_fld_char(paragraph, "begin", font_name=font_name, size_pt=size_pt)
                _add_instr_text(paragraph, f" ADDIN ZOTERO_ITEM CSL_CITATION {json.dumps(payload, ensure_ascii=False)} ", font_name=font_name, size_pt=size_pt)
                _add_fld_char(paragraph, "separate", font_name=font_name, size_pt=size_pt)
                _set_run_font(paragraph.add_run(field_display), font_name=font_name, size_pt=size_pt, bold=base_bold, italic=base_italic)
                _add_fld_char(paragraph, "end", font_name=font_name, size_pt=size_pt)
            pos = m.end()
        if pos < len(text):
            _append_markdown_runs(paragraph, text[pos:], font_name=font_name, size_pt=size_pt, base_bold=base_bold, base_italic=base_italic)


def _resolve_style(doc: Document, style_map: dict, role: str, fallback: str = "Normal"):
    candidate = style_map.get(role) or fallback
    for name in (candidate, fallback, "Normal"):
        try:
            return doc.styles[name]
        except KeyError:
            continue
    return doc.styles[0]


def _clear_template_body(doc: Document, keep_preamble: int = 0) -> list:
    """Clear sample template body while preserving optional preamble blocks and intermediate section breaks."""
    body = doc._body._body
    kept_blocks = 0
    saved_sect_prs: list = []
    for child in list(body):
        tag = child.tag.split("}")[-1]
        if tag == "sectPr":
            continue
        if tag in ("p", "tbl") and kept_blocks < keep_preamble:
            kept_blocks += 1
            continue
        if tag == "p":
            ppr = child.find(qn("w:pPr"))
            if ppr is not None:
                inner_sect = ppr.find(qn("w:sectPr"))
                if inner_sect is not None:
                    saved_sect_prs.append(parse_xml(inner_sect.xml))
        body.remove(child)
    return saved_sect_prs


def _insert_frontmatter_section_break(doc: Document, sect_pr_el) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    pPr = p._p.get_or_add_pPr()
    pPr.append(sect_pr_el)


def _add_booktabs_table(doc: Document, rows_md: list[list[str]], content_width_cm: float, cit_engine: CitationEngine, font_name: str | None = None) -> None:
    n_rows, n_cols = len(rows_md), len(rows_md[0])
    max_w = max(5.5, content_width_cm - 0.1)
    col_lens = [max([len(re.sub(r"[*_`]", "", r[c])) for r in rows_md] + [4]) for c in range(n_cols)]
    raw_w = [max(1.1, min(6.0, float(l) ** 0.72)) for l in col_lens]
    tot_w = sum(raw_w) or 1.0
    widths_cm = [round(max_w * w_i / tot_w, 2) for w_i in raw_w]
    widths_cm[-1] = round(max_w - sum(widths_cm[:-1]), 2)

    tbl = doc.add_table(rows=n_rows, cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    old_b = tblPr.find(qn("w:tblBorders"))
    if old_b is not None:
        tblPr.remove(old_b)
    _insert_xsd_order(
        tblPr,
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
            '<w:left w:val="none"/><w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
            '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
            "</w:tblBorders>"
        ),
        XSD_TBLPR_ORDER,
    )
    font_pt = 8.0 if (content_width_cm < 9.5 or n_cols >= 6) else 9.0 if n_cols >= 4 else 9.5
    keep_whole = n_rows <= 8
    for r_i, row_data in enumerate(rows_md):
        is_hdr = r_i == 0
        trPr = tbl.rows[r_i]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if is_hdr:
            trPr.append(OxmlElement("w:tblHeader"))
        kwn = True if keep_whole else (is_hdr or r_i == n_rows - 1)
        for c_i, cell_txt in enumerate(row_data):
            cell = tbl.cell(r_i, c_i)
            cell.width = Cm(widths_cm[c_i])
            if is_hdr:
                tcPr = cell._tc.get_or_add_tcPr()
                _insert_xsd_order(
                    tcPr,
                    parse_xml(f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/></w:tcBorders>'),
                    ("tcW", "gridSpan", "hMerge", "vMerge", "tcBorders"),
                )
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.keep_with_next = kwn
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (is_hdr or c_i == 0) else WD_ALIGN_PARAGRAPH.LEFT
            cit_engine.append_rich_line(p, cell_txt.strip(), font_name=font_name, size_pt=font_pt, base_bold=is_hdr)


class _BibHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.runs: list[tuple[str, bool]] = []
        self._italic = False

    def handle_starttag(self, tag, attrs):
        if tag in ("i", "em"):
            self._italic = True

    def handle_endtag(self, tag):
        if tag in ("i", "em"):
            self._italic = False

    def handle_data(self, data):
        if data:
            self.runs.append((html.unescape(data), self._italic))


def _extract_authors(item: dict) -> list[tuple[str, str]]:
    """Normalize both CSL-JSON `author` and Zotero `creators` into [(family_or_literal, given), ...]."""
    out: list[tuple[str, str]] = []
    if item.get("author"):
        for a in item["author"]:
            if a.get("literal"):
                out.append((a["literal"], ""))
            else:
                out.append((a.get("family", ""), a.get("given", "")))
        return out
    creators = [c for c in item.get("creators", []) if c.get("creatorType", "author") == "author"] or item.get("creators", [])
    for c in creators:
        if c.get("name"):
            out.append((c["name"], ""))
        else:
            out.append((c.get("lastName", ""), c.get("firstName", "")))
    return out


def _extract_year(item: dict) -> str:
    dp = item.get("issued", {}).get("date-parts", [[]])
    if isinstance(dp, list) and dp and isinstance(dp[0], list) and dp[0]:
        return str(dp[0][0])[:4]
    raw_d = str(item.get("issued", {}).get("literal") or item.get("issued", {}).get("raw") or item.get("date") or "")
    m = re.search(r"(?:19|20)\d{2}", raw_d)
    return m.group(0) if m else "n.d."


def _format_authors_by_style(item: dict, style_name: str) -> str:
    authors = _extract_authors(item)
    if not authors:
        return ""
    is_numeric = any(k in style_name.lower() for k in ("ieee", "vancouver", "nature"))
    fmt: list[str] = []
    for fam, giv in authors:
        if not giv:
            fmt.append(fam)
        else:
            inits = " ".join(p[0].upper() + "." for p in re.split(r"[\s\-]+", giv.strip()) if p)
            fmt.append(f"{inits} {fam}" if "ieee" in style_name.lower() else f"{fam}, {inits}")
    if len(fmt) == 1:
        return fmt[0]
    if is_numeric:
        return ", ".join(fmt[:-1]) + ", and " + fmt[-1] if len(fmt) <= 6 else f"{fmt[0]} et al."
    if len(fmt) <= 20:
        return ", ".join(fmt[:-1]) + ", & " + fmt[-1]
    return ", ".join(fmt[:19]) + ", ... " + fmt[-1]


def _render_references(doc: Document, cit_engine: CitationEngine, zmap: dict, style_map: dict, lang: str, citation_style: str = "APA 7th", font_name: str | None = None, size_pt: float | None = None) -> None:
    keys = list(cit_engine.emitted_keys)
    items = zmap.get("items", {})
    if not keys:
        return

    heading_txt = "Daftar Pustaka" if lang == "id" else "References"
    ph = doc.add_paragraph(style=_resolve_style(doc, style_map, "heading_1", "Heading 1"))
    ph.paragraph_format.keep_with_next = True
    _set_run_font(ph.add_run(heading_txt), font_name=font_name, bold=True)

    c_lower = citation_style.lower()
    is_ieee = "ieee" in c_lower
    is_vancouver = "vancouver" in c_lower or "numeric" in c_lower
    is_numbered = is_ieee or is_vancouver

    bib_rows: list[tuple[str, list[tuple[str, bool]]]] = []
    bib_html = zmap.get("bibliography_html", {})
    for idx, k in enumerate(keys, 1):
        item = items.get(k, {})
        if k in bib_html and not is_numbered:
            parser = _BibHTMLParser()
            parser.feed(bib_html[k])
            plain = "".join(t for t, _ in parser.runs)
            bib_rows.append((plain.lower(), parser.runs))
        else:
            auth = _format_authors_by_style(item, citation_style)
            year = _extract_year(item)
            title = item.get("title", k)
            container = item.get("container-title") or item.get("publicationTitle") or item.get("publisher") or ""
            vol = item.get("volume", "")
            issue = item.get("issue", "")
            pages = item.get("page") or item.get("pages") or ""
            doi = item.get("DOI", "")

            if is_ieee:
                runs: list[tuple[str, bool]] = [(f"[{idx}] {auth}, \"{title},\" ", False)]
                if container:
                    runs.append((container, True))
                    if vol:
                        runs.append((f", vol. {vol}", False))
                    if issue:
                        runs.append((f", no. {issue}", False))
                    if pages:
                        runs.append((f", pp. {pages}", False))
                runs.append((f", {year}.", False))
                if doi:
                    runs.append((f" doi: {doi}.", False))
            elif is_vancouver:
                runs = [(f"{idx}. {auth}. {title}. ", False)]
                if container:
                    runs.append((f"{container}. ", True))
                runs.append((f"{year};{vol}" + (f"({issue})" if issue else "") + (f":{pages}." if pages else "."), False))
                if doi:
                    runs.append((f" https://doi.org/{doi}", False))
            else:
                runs = [(f"{auth} ({year}). {title}. ", False)]
                if container:
                    runs.append((container, True))
                    if vol:
                        runs.append((f", {vol}", True))
                        if issue:
                            runs.append((f"({issue})", False))
                    if pages:
                        runs.append((f", {pages}", False))
                    runs.append((".", False))
                if doi:
                    runs.append((f" https://doi.org/{doi}", False))
            plain = "".join(t for t, _ in runs)
            bib_rows.append((f"{idx:05d}" if is_numbered else plain.lower(), runs))

    if not is_numbered:
        bib_rows.sort(key=lambda x: x[0])
    ref_style = _resolve_style(doc, style_map, "reference", style_map.get("body", "Normal"))
    for _, runs in bib_rows:
        p = doc.add_paragraph(style=ref_style)
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.75)
        p.paragraph_format.space_after = Pt(4)
        for text_part, is_it in runs:
            _set_run_font(p.add_run(text_part), font_name=font_name, size_pt=size_pt, italic=is_it)


def _render_markdown_stream(
    doc: Document,
    raw_md: str,
    cfg: dict,
    blueprint: dict,
    cit_engine: CitationEngine,
    ws_root: pathlib.Path,
    override_font: str | None = None,
    override_pt: float | None = None,
) -> None:
    body = re.sub(r"^---\n.*?\n---\n+", "", raw_md, flags=re.S)
    lines = body.splitlines()
    style_map = blueprint.get("style_map", {})
    content_w = float(blueprint.get("page", {}).get("content_width_cm", 15.5))
    fig_map = cfg.get("paths", {}).get("figures", {})
    lang = cfg.get("language") or blueprint.get("constraints", {}).get("language", "en")

    body_style = _resolve_style(doc, style_map, "body", "Normal")
    h1_style = _resolve_style(doc, style_map, "heading_1", "Heading 1")
    h2_style = _resolve_style(doc, style_map, "heading_2", "Heading 2")
    h3_style = _resolve_style(doc, style_map, "heading_3", "Heading 3")
    quote_style = _resolve_style(doc, style_map, "quote", body_style.name)
    cap_style = _resolve_style(doc, style_map, "caption", body_style.name)
    auto_nums = blueprint.get("heading_auto_numbered", {})

    def _clean_heading_text(txt: str, role: str) -> str:
        if auto_nums.get(role):
            return re.sub(r"^\d+(?:\.\d+)*[.)]?\s+", "", txt).strip()
        return txt

    def _next_nonempty(idx: int) -> str:
        for k in range(idx + 1, len(lines)):
            t = lines[k].strip()
            if t:
                return t
        return ""

    i = 0
    in_code = False
    skip_next_fig = False
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.startswith("```"):
            in_code = not in_code
            i += 1
            continue
        if in_code:
            i += 1
            continue

        # Headings: # / ## -> H1, ### -> H2, #### -> H3
        if s.startswith("#### "):
            p = doc.add_paragraph(style=h3_style)
            p.paragraph_format.keep_with_next = True
            _append_markdown_runs(p, _clean_heading_text(s[5:].strip(), "heading_3"), font_name=override_font)
            skip_next_fig = False
            i += 1
            continue
        if s.startswith("### "):
            p = doc.add_paragraph(style=h2_style)
            p.paragraph_format.keep_with_next = True
            _append_markdown_runs(p, _clean_heading_text(s[4:].strip(), "heading_2"), font_name=override_font)
            skip_next_fig = False
            i += 1
            continue
        if s.startswith("## ") or s.startswith("# "):
            txt_h = s[3:].strip() if s.startswith("## ") else s[2:].strip()
            p = doc.add_paragraph(style=h1_style)
            p.paragraph_format.keep_with_next = True
            _append_markdown_runs(p, _clean_heading_text(txt_h, "heading_1"), font_name=override_font)
            skip_next_fig = False
            i += 1
            continue

        if s.startswith("> "):
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            p = doc.add_paragraph(style=quote_style)
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.right_indent = Cm(1.0)
            cit_engine.append_rich_line(p, " ".join(q_lines), font_name=override_font, size_pt=override_pt)
            skip_next_fig = False
            continue

        eq_m = re.match(r"^\$\$(.+?)\$\$\s*(?:\(([^)]+)\))?$", s)
        if eq_m:
            tbl = doc.add_table(rows=1, cols=2)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = False
            _set_borderless_table(tbl)
            eq_w = max(5.0, content_w - 1.4)
            tbl.cell(0, 0).width = Cm(eq_w)
            tbl.cell(0, 1).width = Cm(1.4)
            p0 = tbl.cell(0, 0).paragraphs[0]
            p1 = tbl.cell(0, 1).paragraphs[0]
            p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            _set_run_font(p0.add_run(eq_m.group(1).strip()), font_name=override_font, size_pt=override_pt, italic=True)
            if eq_m.group(2):
                _set_run_font(p1.add_run(f"({eq_m.group(2).strip()})"), font_name=override_font, size_pt=override_pt)
            skip_next_fig = False
            i += 1
            continue

        tbl_cap_m = re.match(r"^(?:Table|Tabel)\s+([0-9IVX]+(?:[.\-]\d+)?)[:.\s]+(.*)$", s, re.I)
        if tbl_cap_m and _next_nonempty(i).startswith("|"):
            p = doc.add_paragraph(style=cap_style)
            p.paragraph_format.keep_with_next = True
            _append_markdown_runs(p, s, font_name=override_font, size_pt=(override_pt - 1 if override_pt else None), base_bold=True)
            skip_next_fig = False
            i += 1
            continue

        if s.startswith("|"):
            rows_md = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rs = lines[i].strip()
                if re.fullmatch(r"\|[\s:\-|]+\|", rs):
                    i += 1
                    continue
                rows_md.append([c.strip().replace("\\|", "/") for c in re.split(r"(?<!\\)\|", rs.strip("|"))])
                i += 1
            if rows_md:
                _add_booktabs_table(doc, rows_md, content_w, cit_engine, font_name=override_font)
            skip_next_fig = False
            continue

        fig_cap_m = re.match(r"^(?:Figure|Fig\.|Gambar)\s+([0-9IVX]+(?:[.\-]\d+)?)[:.\s]+(.*)$", s, re.I)
        if fig_cap_m and (fig_cap_m.group(1) in fig_map or _next_nonempty(i).startswith("![")):
            p = doc.add_paragraph(style=cap_style)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            _append_markdown_runs(p, s, font_name=override_font, size_pt=(override_pt - 1 if override_pt else None), base_bold=True)
            fkey = fig_cap_m.group(1)
            if fkey in fig_map and (ws_root / fig_map[fkey]).exists():
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.add_run().add_picture(str(ws_root / fig_map[fkey]), width=Cm(min(14.5, max(5.5, content_w - 0.2))))
                skip_next_fig = True
            else:
                skip_next_fig = False
            i += 1
            continue

        img_m = re.match(r"^!\[(.*?)\]\((.+?)\)$", s)
        if img_m:
            if skip_next_fig:
                skip_next_fig = False
                i += 1
                continue
            img_path = ws_root / img_m.group(2)
            if img_path.exists():
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.keep_with_next = bool(img_m.group(1).strip())
                p_img.add_run().add_picture(str(img_path), width=Cm(min(14.5, max(5.5, content_w - 0.2))))
                if img_m.group(1).strip():
                    pc = doc.add_paragraph(style=cap_style)
                    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    _append_markdown_runs(pc, img_m.group(1).strip(), font_name=override_font, size_pt=(override_pt - 1 if override_pt else None))
            i += 1
            continue

        skip_next_fig = False
        if re.match(r"^(?:Source|Sources|Note|Notes|Sumber|Catatan)\s*:", s, re.I):
            p = doc.add_paragraph(style=body_style)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.line_spacing = 1.0
            cit_engine.append_rich_line(p, s, font_name=override_font, size_pt=(override_pt - 1.5 if override_pt else 9.0), base_italic=True)
            i += 1
            continue

        if s.startswith("- ") or re.match(r"^\d+\.\s+", s):
            txt_item = ("•  " + s[2:].strip()) if s.startswith("- ") else s
            p = doc.add_paragraph(style=body_style)
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.45)
            cit_engine.append_rich_line(p, txt_item, font_name=override_font, size_pt=override_pt)
            i += 1
            continue

        p = doc.add_paragraph(style=body_style)
        if lang == "id" and body_style.name == "Normal" and override_pt is not None:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        cit_engine.append_rich_line(p, s, font_name=override_font, size_pt=override_pt)
        i += 1


def _build_clean_imrad_doc(cfg: dict) -> tuple[Document, dict]:
    doc = Document()
    fmt = cfg.get("clean_fallback", {})
    paper = fmt.get("paper_size", "A4")
    cols = int(fmt.get("columns", 1))
    font_name = fmt.get("font_family", "Times New Roman")
    size_pt = float(fmt.get("font_size_pt", 11.5))
    line_sp = float(fmt.get("line_spacing", 1.5))

    sec = doc.sections[0]
    if paper.lower() == "letter":
        sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)
    else:
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Cm(2.54)

    if cols == 2:
        cols_el = sec._sectPr.find(qn("w:cols"))
        if cols_el is None:
            cols_el = OxmlElement("w:cols")
            sec._sectPr.append(cols_el)
        cols_el.set(qn("w:num"), "2")
        cols_el.set(qn("w:space"), "425")

    normal = doc.styles["Normal"]
    normal.font.name = font_name
    normal.font.size = Pt(size_pt)
    normal.paragraph_format.line_spacing = line_sp
    normal.paragraph_format.space_after = Pt(6)

    for lvl, sz in [("Heading 1", size_pt + 2), ("Heading 2", size_pt + 0.5), ("Heading 3", size_pt)]:
        hs = doc.styles[lvl]
        hs.font.name = font_name
        hs.font.size = Pt(sz)
        hs.font.bold = True
        hs.paragraph_format.space_before = Pt(12)
        hs.paragraph_format.space_after = Pt(4)

    p_hdr = sec.header.paragraphs[0]
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if cfg.get("short_title"):
        _set_run_font(p_hdr.add_run(cfg["short_title"]), font_name=font_name, size_pt=9.0, italic=True)

    p_ftr = sec.footer.paragraphs[0]
    p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _add_field(p_ftr, " PAGE ", "1", font_name=font_name, size_pt=9.0)

    usable_w = round(sec.page_width.cm - 5.08, 2)
    col_w = round((usable_w - (0.75 if cols == 2 else 0.0)) / max(1, cols), 2)
    bp = {
        "page": {"paper_size": paper, "columns": cols, "content_width_cm": col_w},
        "style_map": {"title": "Title", "heading_1": "Heading 1", "heading_2": "Heading 2", "heading_3": "Heading 3", "body": "Normal"},
        "constraints": {"language": cfg.get("language", "en")},
    }
    return doc, bp


def build_paper(cfg_path: pathlib.Path, blueprint_path: pathlib.Path | None, out_override: pathlib.Path | None, mode_override: str, force: bool) -> pathlib.Path:
    ws_root = resolve_workspace_root(cfg_path.parent)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    blueprint = json.loads(blueprint_path.read_text(encoding="utf-8")) if (blueprint_path and blueprint_path.exists()) else {}

    tpl_rel = cfg.get("active_template") or blueprint.get("template_path", "")
    tpl_path = (ws_root / tpl_rel) if tpl_rel else None
    use_clone = (
        mode_override == "clone"
        or (mode_override == "auto" and tpl_path is not None and tpl_path.exists() and tpl_path.suffix.lower() == ".docx")
    )

    out_rel = out_override or pathlib.Path(cfg.get("paths", {}).get("output_docx", "04. Output/Manuscript_Ready.docx"))
    out_path = out_rel if out_rel.is_absolute() else (ws_root / out_rel)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    check_overwrite_allowed(out_path, workspace_root=ws_root, force=force)

    override_font = None
    override_pt = None
    saved_sect_prs: list = []
    if use_clone and tpl_path and tpl_path.exists():
        doc = Document(str(tpl_path))
        keep_pre = int(blueprint.get("clone_options", {}).get("keep_preamble_paragraphs", 0))
        saved_sect_prs = _clear_template_body(doc, keep_preamble=keep_pre)
    else:
        doc, fallback_bp = _build_clean_imrad_doc(cfg)
        existing_constraints = blueprint.get("constraints", {}) if blueprint else {}
        blueprint = fallback_bp
        if existing_constraints:
            blueprint["constraints"].update(existing_constraints)
        fmt = cfg.get("clean_fallback", {})
        override_font = fmt.get("font_family", "Times New Roman")
        override_pt = float(fmt.get("font_size_pt", 11.5))

    style_map = blueprint.get("style_map", {})
    lang = cfg.get("language") or blueprint.get("constraints", {}).get("language", "en")
    blind_review = bool(cfg.get("blind_review") or blueprint.get("constraints", {}).get("blind_review", False))

    # 1. Title
    title_txt = cfg.get("title", "Untitled Research Paper")
    p_title = doc.add_paragraph(style=_resolve_style(doc, style_map, "title", "Title"))
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(8)
    _set_run_font(p_title.add_run(title_txt), font_name=override_font, bold=True)

    # 2. Authors & Affiliations (hidden when blind_review=True)
    if not blind_review and cfg.get("authors"):
        author_names = []
        affil_lines = []
        for idx, au in enumerate(cfg["authors"], 1):
            nm = au.get("name", "")
            orcid = f" [ORCID: {au['orcid']}]" if au.get("orcid") else ""
            star = "*" if au.get("corresponding") else ""
            author_names.append(f"{nm}{star}{orcid}")
            if au.get("affiliation"):
                affil_lines.append(f"({idx}) {au['affiliation']}" + (f" - {au['email']}" if au.get("email") and au.get("corresponding") else ""))
        p_au = doc.add_paragraph(style=_resolve_style(doc, style_map, "author", style_map.get("body", "Normal")))
        p_au.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_run_font(p_au.add_run(", ".join(author_names)), font_name=override_font, size_pt=override_pt, bold=True)
        for af in affil_lines:
            p_af = doc.add_paragraph(style=_resolve_style(doc, style_map, "affiliation", style_map.get("body", "Normal")))
            p_af.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _set_run_font(p_af.add_run(af), font_name=override_font, size_pt=(override_pt - 1.5 if override_pt else None), italic=True)
    elif blind_review:
        p_bl = doc.add_paragraph(style=_resolve_style(doc, style_map, "body", "Normal"))
        p_bl.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_run_font(p_bl.add_run("[Author Information Redacted for Double-Blind Peer Review]"), font_name=override_font, italic=True)

    # 3. Abstract & Keywords
    abstract_txt = cfg.get("abstract", "").strip()
    if not abstract_txt and cfg.get("paths", {}).get("abstract_md"):
        abs_file = ws_root / cfg["paths"]["abstract_md"]
        if abs_file.exists():
            abstract_txt = re.sub(r"^---\n.*?\n---\n+", "", abs_file.read_text(encoding="utf-8"), flags=re.S).strip()
            abstract_txt = re.sub(r"^#+\s+.*\n+", "", abstract_txt).strip()
    if abstract_txt:
        abs_lbl = "Abstrak" if lang == "id" else "Abstract"
        p_ah = doc.add_paragraph(style=_resolve_style(doc, style_map, "abstract_heading", style_map.get("heading_1", "Heading 1")))
        _set_run_font(p_ah.add_run(abs_lbl), font_name=override_font, bold=True)
        p_ab = doc.add_paragraph(style=_resolve_style(doc, style_map, "abstract", style_map.get("body", "Normal")))
        p_ab.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _append_markdown_runs(p_ab, abstract_txt, font_name=override_font, size_pt=override_pt)

    kws = cfg.get("keywords", [])
    if kws:
        kw_lbl = "Kata Kunci: " if lang == "id" else "Keywords: "
        p_kw = doc.add_paragraph(style=_resolve_style(doc, style_map, "keywords", style_map.get("body", "Normal")))
        _set_run_font(p_kw.add_run(kw_lbl), font_name=override_font, size_pt=override_pt, bold=True)
        _set_run_font(p_kw.add_run("; ".join(kws)), font_name=override_font, size_pt=override_pt, italic=True)

    jel_codes = cfg.get("jel_codes", [])
    if jel_codes:
        p_jel = doc.add_paragraph(style=_resolve_style(doc, style_map, "keywords", style_map.get("body", "Normal")))
        _set_run_font(p_jel.add_run("JEL Classification: "), font_name=override_font, size_pt=override_pt, bold=True)
        _set_run_font(p_jel.add_run(", ".join(jel_codes)), font_name=override_font, size_pt=override_pt)

    # Restore multi-section break (e.g., 1-col frontmatter -> 2-col body) after frontmatter
    if saved_sect_prs:
        _insert_frontmatter_section_break(doc, saved_sect_prs[0])

    # 4. Citation engine
    zmap_rel = cfg.get("paths", {}).get("zotero_map", "01. Literature/zotero_map.json")
    specs_rel = cfg.get("paths", {}).get("citation_specs", "03. Drafts/citation_specs.json")
    zmap = json.loads((ws_root / zmap_rel).read_text(encoding="utf-8")) if (ws_root / zmap_rel).exists() else {}
    specs = json.loads((ws_root / specs_rel).read_text(encoding="utf-8")) if (ws_root / specs_rel).exists() else []
    cit_engine = CitationEngine(zmap, specs, provider=cfg.get("citation_provider", "zotero"))

    # 5. Body sections
    manuscript_files = cfg.get("paths", {}).get("sections", [])
    if not manuscript_files and cfg.get("paths", {}).get("manuscript_md"):
        manuscript_files = [cfg["paths"]["manuscript_md"]]
    for rel_md in manuscript_files:
        md_p = ws_root / rel_md
        if md_p.exists():
            _render_markdown_stream(doc, md_p.read_text(encoding="utf-8"), cfg, blueprint, cit_engine, ws_root, override_font=override_font, override_pt=override_pt)

    # 6. Declarations (skip identifying ones during blind review)
    decls = cfg.get("declarations", {})
    if decls:
        decl_title = "Deklarasi" if lang == "id" else "Declarations"
        p_dh = doc.add_paragraph(style=_resolve_style(doc, style_map, "heading_1", "Heading 1"))
        _set_run_font(p_dh.add_run(decl_title), font_name=override_font, bold=True)
        for k, v in decls.items():
            if not v:
                continue
            if blind_review and k.lower() in ("acknowledgements", "ucapan terima kasih", "funding"):
                continue
            p_d = doc.add_paragraph(style=_resolve_style(doc, style_map, "body", "Normal"))
            _set_run_font(p_d.add_run(f"{k}: "), font_name=override_font, size_pt=override_pt, bold=True)
            cit_engine.append_rich_line(p_d, str(v), font_name=override_font, size_pt=override_pt)

    # 7. References
    cit_style = cfg.get("citation_style") or blueprint.get("constraints", {}).get("citation_style", "APA 7th")
    _render_references(doc, cit_engine, zmap, style_map, lang, citation_style=cit_style, font_name=override_font, size_pt=override_pt)

    # Sync core author metadata
    if not blind_review and cfg.get("authors"):
        doc.core_properties.author = ", ".join(a.get("name", "") for a in cfg["authors"] if a.get("name"))
    elif blind_review:
        doc.core_properties.author = "Anonymous"
    doc.core_properties.title = title_txt

    doc.save(str(out_path))
    record_output(out_path, workspace_root=ws_root, generator="build_paper_docx.py")
    print(f"OK: Built manuscript DOCX ({'clone' if use_clone else 'clean_imrad'}) -> {out_path}")

    # Emit separate Title_Page.docx automatically when blind_review=True
    if blind_review and cfg.get("authors"):
        tp_rel = pathlib.Path(cfg.get("paths", {}).get("title_page_docx", out_path.parent / "Title_Page.docx"))
        tp_path = tp_rel if tp_rel.is_absolute() else (ws_root / tp_rel)
        check_overwrite_allowed(tp_path, workspace_root=ws_root, force=force)
        tp_doc = Document()
        tp_sec = tp_doc.sections[0]
        tp_sec.page_width, tp_sec.page_height = Cm(21.0), Cm(29.7)
        tp_sec.top_margin = tp_sec.bottom_margin = tp_sec.left_margin = tp_sec.right_margin = Cm(2.54)
        tp_font = override_font or "Times New Roman"

        p_hdr = tp_doc.add_paragraph()
        _set_run_font(p_hdr.add_run("TITLE PAGE (CONTAINS IDENTIFYING AUTHOR INFORMATION)" if lang != "id" else "HALAMAN JUDUL (MEMUAT IDENTITAS PENULIS)"), font_name=tp_font, size_pt=10.0, bold=True)
        p_t = tp_doc.add_paragraph()
        p_t.paragraph_format.space_before = Pt(8)
        _set_run_font(p_t.add_run(title_txt), font_name=tp_font, size_pt=14.0, bold=True)
        if cfg.get("short_title"):
            p_st = tp_doc.add_paragraph()
            _set_run_font(p_st.add_run(("Running Head: " if lang != "id" else "Judul Singkat: ") + cfg["short_title"]), font_name=tp_font, size_pt=10.5, italic=True)
        p_auh = tp_doc.add_paragraph()
        p_auh.paragraph_format.space_before = Pt(10)
        _set_run_font(p_auh.add_run("Authors & Affiliations" if lang != "id" else "Penulis & Afiliasi"), font_name=tp_font, size_pt=11.5, bold=True)
        for idx, au in enumerate(cfg["authors"], 1):
            star = " (Corresponding Author)" if au.get("corresponding") else ""
            orcid = f" | ORCID: {au['orcid']}" if au.get("orcid") else ""
            email = f" | Email: {au['email']}" if au.get("email") else ""
            p_a = tp_doc.add_paragraph()
            _set_run_font(p_a.add_run(f"{idx}. {au.get('name', '')}{star} - {au.get('affiliation', '')}{orcid}{email}"), font_name=tp_font, size_pt=10.5)
        if decls:
            p_dh2 = tp_doc.add_paragraph()
            p_dh2.paragraph_format.space_before = Pt(10)
            _set_run_font(p_dh2.add_run("Author Disclosures & Declarations" if lang != "id" else "Deklarasi Penulis"), font_name=tp_font, size_pt=11.5, bold=True)
            for dk, dv in decls.items():
                if dv:
                    p_dv = tp_doc.add_paragraph()
                    _set_run_font(p_dv.add_run(f"{dk}: "), font_name=tp_font, size_pt=10.5, bold=True)
                    _set_run_font(p_dv.add_run(str(dv)), font_name=tp_font, size_pt=10.5)
        tp_doc.save(str(tp_path))
        record_output(tp_path, workspace_root=ws_root, generator="build_paper_docx.py")
        print(f"OK: Built Double-Blind companion Title Page -> {tp_path}")

    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build publication manuscript .docx using user template clone or clean IMRaD fallback.")
    parser.add_argument("--config", type=pathlib.Path, default=pathlib.Path("kajian_config.json"), help="Path to kajian_config.json")
    parser.add_argument("--blueprint", type=pathlib.Path, default=pathlib.Path("03. Drafts/template_blueprint.json"), help="Path to template_blueprint.json")
    parser.add_argument("--out", type=pathlib.Path, default=None, help="Override output .docx path")
    parser.add_argument("--mode", choices=["auto", "clone", "clean_imrad"], default="auto", help="Build mode")
    parser.add_argument("--force", action="store_true", help="Overwrite existing manually modified output after explicit user confirmation (creates backup)")
    args = parser.parse_args()

    if not args.config.exists():
        raise SystemExit(f"[ERROR] Config file not found: {args.config}")

    build_paper(args.config, args.blueprint, args.out, args.mode, args.force)


if __name__ == "__main__":
    main()
