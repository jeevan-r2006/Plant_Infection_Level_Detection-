"""
Generator for SIH25015 FCV Mini-Project Report (.docx & .pdf).
Strictly formatted according to Section 6 (Mini Project Report Template, Pages 9-10)
of FUNDAMENTALS OF COMPUTER VISION (24CIT532) — NCET, Bengaluru.

Includes:
- Cover Page with exact Page 9 metadata table + NCET/VTU college header & logos
- Bonafide Certificate & Table of Contents
- All 14 required sections (1. Abstract through 14. Appendix)
- Exact FCV Module (I-V) Mapping Table
- Verified code snippets, dataset statistics, confusion matrix, multi-specimen outputs,
  and actual test results from test_full_system.py & test_ui_interactions.py
"""

import os
import sys
import json
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

DOCX_PRIMARY_PATH = "Intelligent_Pesticide_Sprinkling_Project_Report.docx"
ASSETS_DIR = "report_assets"


def apply_times_new_roman(font_obj, size_pt=None, bold=None, italic=None, color_rgb=None):
    """Enforces Times New Roman across both python-docx properties and WordprocessingML rFonts."""
    font_obj.name = "Times New Roman"
    if size_pt is not None:
        font_obj.size = Pt(size_pt)
    if bold is not None:
        font_obj.bold = bold
    if italic is not None:
        font_obj.italic = italic
    if color_rgb is not None:
        font_obj.color.rgb = color_rgb
    rPr = font_obj._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = parse_xml(
            f'<w:rFonts {nsdecls("w")} w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
            f'w:cs="Times New Roman" w:eastAsia="Times New Roman"/>'
        )
        rPr.append(rFonts)
    else:
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rFonts.set(qn(attr), "Times New Roman")


def configure_document_styles(doc):
    """Sets Times New Roman, 10 pt body with 1.1 line spacing, and 12 pt bold main headings."""
    for style_name in ("Normal", "List Bullet", "Heading 1", "Heading 2", "Heading 3"):
        if style_name in doc.styles:
            st = doc.styles[style_name]
            apply_times_new_roman(st.font, color_rgb=RGBColor(0, 0, 0))
            if style_name in ("Normal", "List Bullet"):
                st.font.size = Pt(10)
                st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                st.paragraph_format.line_spacing = 1.1
            elif style_name == "Heading 1":
                apply_times_new_roman(st.font, size_pt=12, bold=True, color_rgb=RGBColor(30, 58, 95))
            elif style_name == "Heading 2":
                apply_times_new_roman(st.font, size_pt=10.5, bold=True, color_rgb=RGBColor(15, 23, 42))
            elif style_name == "Heading 3":
                apply_times_new_roman(st.font, size_pt=10, bold=True, italic=True, color_rgb=RGBColor(30, 41, 59))


def set_cell_background(cell, fill_hex):
    """Sets background shading of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
    """Sets inner cell padding in twips."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def set_cell_border(cell, top=None, bottom=None, left=None, right=None):
    """Sets borders on a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}/>')
    for edge, val in {'top': top, 'bottom': bottom, 'left': left, 'right': right}.items():
        if val:
            b_xml = parse_xml(
                f'<w:{edge} {nsdecls("w")} w:val="{val.get("val", "single")}" '
                f'w:sz="{val.get("sz", 4)}" w:space="0" w:color="{val.get("color", "000000")}"/>'
            )
        else:
            b_xml = parse_xml(f'<w:{edge} {nsdecls("w")} w:val="none"/>')
        tcBorders.append(b_xml)
    tcPr.append(tcBorders)


def create_styled_table(doc, headers, data, col_widths=None, header_bg="1E3A5F", cell_vpad=40, font_pt=8.5, add_spacer=True):
    """Creates a clean compact academic table spanning the 7.3 in content width."""
    table = doc.add_table(rows=len(data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Prevent row split across pages where possible & repeat header row
    trPr_hdr = table.rows[0]._tr.get_or_add_trPr()
    trPr_hdr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr_hdr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_background(hdr_cells[i], header_bg)
        set_cell_margins(hdr_cells[i], top=60, bottom=60, left=85, right=85)
        set_cell_border(
            hdr_cells[i],
            top={"val": "single", "sz": 8, "color": "1E3A5F"},
            bottom={"val": "single", "sz": 8, "color": "1E3A5F"},
            left={"val": "single", "sz": 4, "color": "335577"},
            right={"val": "single", "sz": 4, "color": "335577"},
        )
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.08
        p.paragraph_format.keep_with_next = True
        for run in p.runs:
            apply_times_new_roman(run.font, size_pt=font_pt + 0.5, bold=True, color_rgb=RGBColor(255, 255, 255))

    for r_idx, row in enumerate(data):
        trPr = table.rows[r_idx + 1]._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        row_cells = table.rows[r_idx + 1].cells
        bg_color = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        is_last = (r_idx == len(data) - 1)
        b_bottom = {"val": "single", "sz": 8, "color": "1E3A5F"} if is_last else {"val": "single", "sz": 4, "color": "CBD5E1"}

        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = str(val)
            row_cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx], top=cell_vpad, bottom=cell_vpad, left=85, right=85)
            set_cell_border(
                row_cells[c_idx],
                top={"val": "single", "sz": 4, "color": "CBD5E1"},
                bottom=b_bottom,
                left={"val": "single", "sz": 4, "color": "CBD5E1"},
                right={"val": "single", "sz": 4, "color": "CBD5E1"},
            )
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.line_spacing = 1.08
            val_str = str(val)
            if val_str.endswith("%") or val_str.replace(".", "").isdigit() or val_str in ["PASS", "FAIL"]:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                is_bold = (c_idx == 0 and headers[0] in ["Cover page field", "FCV Module", "Test ID", "SIH Field"])
                apply_times_new_roman(run.font, size_pt=min(font_pt, 9.0), bold=is_bold, color_rgb=RGBColor(0, 0, 0))

    if col_widths:
        tot = sum(col_widths)
        scaled = [w * (7.3 / tot) for w in col_widths] if tot > 0 else col_widths
        for row in table.rows:
            for idx, width in enumerate(scaled):
                row.cells[idx].width = Inches(width)

    if add_spacer:
        p_spacer = doc.add_paragraph()
        p_spacer.paragraph_format.space_before = Pt(0)
        p_spacer.paragraph_format.space_after = Pt(3)
    return table


def add_caption(doc, text):
    """Adds centered italic bold figure/table caption."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    run = p.add_run(text)
    apply_times_new_roman(run.font, size_pt=9.0, bold=True, italic=True, color_rgb=RGBColor(30, 41, 59))


def add_centered_image(doc, image_path, width_inches, caption_text=None):
    """Embeds a centered image with compact footprint and caption."""
    if not os.path.exists(image_path):
        add_body_paragraph(doc, f"[Missing image asset: {image_path}]")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(3)
    p_img.paragraph_format.space_after = Pt(1)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(image_path, width=Inches(min(width_inches * 0.85, 5.5)))
    if caption_text:
        add_caption(doc, caption_text)


def add_heading_styled(doc, text, level, page_break=False):
    """Adds a compact section/subsection heading; flows cleanly unless page_break=True."""
    h = doc.add_heading(text, level=level)
    h.paragraph_format.keep_with_next = True
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if page_break:
        h.paragraph_format.page_break_before = True
    for r in h.runs:
        if level == 1:
            apply_times_new_roman(r.font, size_pt=12, bold=True, color_rgb=RGBColor(30, 58, 95))
            h.paragraph_format.space_before = Pt(0 if page_break else 10)
            h.paragraph_format.space_after = Pt(4)
        elif level == 2:
            apply_times_new_roman(r.font, size_pt=10.5, bold=True, color_rgb=RGBColor(15, 23, 42))
            h.paragraph_format.space_before = Pt(6)
            h.paragraph_format.space_after = Pt(2)
        else:
            apply_times_new_roman(r.font, size_pt=10, bold=True, italic=True, color_rgb=RGBColor(30, 41, 59))
            h.paragraph_format.space_before = Pt(4)
            h.paragraph_format.space_after = Pt(2)
    return h


def add_body_paragraph(doc, text, bold_prefix=""):
    """Adds a justified 10 pt Times New Roman body paragraph with 1.1 line spacing."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        apply_times_new_roman(rp.font, size_pt=10, bold=True, color_rgb=RGBColor(0, 0, 0))
    run = p.add_run(text)
    apply_times_new_roman(run.font, size_pt=10, color_rgb=RGBColor(0, 0, 0))
    return p


def add_bullet_item(doc, text, bold_prefix=""):
    """Adds a justified 10 pt bullet point with 1.1 line spacing."""
    p = doc.add_paragraph(style='List Bullet')
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        apply_times_new_roman(r_pre.font, size_pt=10, bold=True, color_rgb=RGBColor(0, 0, 0))
    run = p.add_run(text)
    apply_times_new_roman(run.font, size_pt=10, color_rgb=RGBColor(0, 0, 0))
    return p


def add_code_block(doc, title, code_text):
    """Adds a cleanly formatted monospace code block inside a light-shaded cell."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(7.3)
    set_cell_background(cell, "F8FAFC")
    set_cell_margins(cell, top=55, bottom=55, left=105, right=105)
    set_cell_border(
        cell,
        top={"val": "single", "sz": 6, "color": "CBD5E1"},
        bottom={"val": "single", "sz": 6, "color": "CBD5E1"},
        left={"val": "single", "sz": 18, "color": "1E3A5F"},
        right={"val": "single", "sz": 6, "color": "CBD5E1"},
    )
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r_title = p.add_run(title + "\n")
    apply_times_new_roman(r_title.font, size_pt=8.5, bold=True, color_rgb=RGBColor(30, 58, 95))

    p_code = cell.add_paragraph()
    p_code.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_code.paragraph_format.space_before = Pt(0)
    p_code.paragraph_format.space_after = Pt(0)
    p_code.paragraph_format.line_spacing = 1.0
    r_code = p_code.add_run(code_text.strip())
    r_code.font.name = "Consolas"
    r_code.font.size = Pt(7.5)
    r_code.font.color.rgb = RGBColor(15, 23, 42)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(3)


def set_single_right_tab(paragraph, pos_inches):
    """Clears Word's inherited center/right style tabs (4680, 9360 dxa) and sets one right tab."""
    pPr = paragraph._p.get_or_add_pPr()
    old_tabs = pPr.find(qn("w:tabs"))
    if old_tabs is not None:
        pPr.remove(old_tabs)
    pos_dxa = int(round(pos_inches * 1440))
    tabs_xml = parse_xml(
        f'<w:tabs {nsdecls("w")}>'
        f'<w:tab w:val="clear" w:pos="4320"/>'
        f'<w:tab w:val="clear" w:pos="4680"/>'
        f'<w:tab w:val="clear" w:pos="8640"/>'
        f'<w:tab w:val="clear" w:pos="9360"/>'
        f'<w:tab w:val="right" w:pos="{pos_dxa}"/>'
        f'</w:tabs>'
    )
    pPr.append(tabs_xml)


def add_page_number_fields(run_container, include_total=True, total_field="SECTIONPAGES"):
    """Inserts dynamic Word PAGE (and optional total) fields."""
    fields = [(" PAGE ", " of "), (f" {total_field} ", "")] if include_total else [(" PAGE ", "")]
    for field_name, suffix in fields:
        r_fld = run_container.add_run()
        apply_times_new_roman(r_fld.font, size_pt=8.0, color_rgb=RGBColor(0, 0, 0))
        r_fld._r.append(parse_xml(r'<w:fldChar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fldCharType="begin"/>'))
        r_fld._r.append(parse_xml(f'<w:instrText xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xml:space="preserve">{field_name}</w:instrText>'))
        r_fld._r.append(parse_xml(r'<w:fldChar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fldCharType="separate"/>'))
        r_fld._r.append(parse_xml(r'<w:fldChar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fldCharType="end"/>'))
        if suffix:
            r_suf = run_container.add_run(suffix)
            apply_times_new_roman(r_suf.font, size_pt=8.0, color_rgb=RGBColor(0, 0, 0))


def configure_section_layout(section, pg_num_fmt="lowerRoman", pg_start=1):
    """Applies compact margins (0.6 in sides, 0.65 in top/bottom), borders, and page number format."""
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.6)
    section.right_margin = Inches(0.6)
    section.header_distance = Inches(0.32)
    section.footer_distance = Inches(0.32)

    sectPr = section._sectPr
    for tag in ("w:pgBorders", "w:pgNumType"):
        existing = sectPr.find(qn(tag))
        if existing is not None:
            sectPr.remove(existing)

    border_xml = parse_xml(
        '<w:pgBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:offsetFrom="page">'
        '<w:top w:val="single" w:sz="8" w:space="12" w:color="000000"/>'
        '<w:left w:val="single" w:sz="8" w:space="12" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="12" w:color="000000"/>'
        '<w:right w:val="single" w:sz="8" w:space="12" w:color="000000"/>'
        '</w:pgBorders>'
    )
    pgnum_xml = parse_xml(
        f'<w:pgNumType xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        f'w:fmt="{pg_num_fmt}" w:start="{pg_start}"/>'
    )

    anchor = sectPr.find(qn("w:cols"))
    if anchor is None:
        anchor = sectPr.find(qn("w:docGrid"))
    if anchor is not None:
        anchor.addprevious(border_xml)
        anchor.addprevious(pgnum_xml)
    else:
        sectPr.append(border_xml)
        sectPr.append(pgnum_xml)


def build_mini_project_report(toc_page_map=None, out_path=None):
    print("[+] Building FCV Mini-Project Report in Page 9-10 Template Format...")
    doc = docx.Document()
    configure_document_styles(doc)

    # Front-matter section: Roman numerals (i=Cover, ii=Bonafide, iii=TOC)
    section_front = doc.sections[0]
    usable_width = Inches(7.3)
    configure_section_layout(section_front, pg_num_fmt="lowerRoman", pg_start=1)
    section_front.different_first_page_header_footer = True

    # First page footer (Cover Page - unnumbered i)
    p_f1 = section_front.first_page_footer.paragraphs[0]
    p_f1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_single_right_tab(p_f1, 7.3)
    r_f1 = p_f1.add_run("Dept. of CSE (AI&ML), NCET Bengaluru\t2026-27")
    apply_times_new_roman(r_f1.font, size_pt=8.0, color_rgb=RGBColor(0, 0, 0))

    # Front pages header (ii, iii)
    p_hdr_f = section_front.header.paragraphs[0]
    p_hdr_f.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_single_right_tab(p_hdr_f, 7.3)
    r_hdr_f = p_hdr_f.add_run("SIH25015: Intelligent Pesticide Sprinkling System\tFCV (24CIT532) Mini Project Report")
    apply_times_new_roman(r_hdr_f.font, size_pt=8.0, color_rgb=RGBColor(0, 0, 0))
    p_hdr_f._p.get_or_add_pPr().append(
        parse_xml(r'<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:bottom w:val="single" w:sz="4" w:space="2" w:color="000000"/></w:pBdr>')
    )

    # Front pages footer (ii, iii -> Roman numerals)
    p_ftr_f = section_front.footer.paragraphs[0]
    p_ftr_f.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_single_right_tab(p_ftr_f, 7.3)
    p_ftr_f._p.get_or_add_pPr().append(
        parse_xml(r'<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:top w:val="single" w:sz="4" w:space="2" w:color="000000"/></w:pBdr>')
    )
    r_ftr_f = p_ftr_f.add_run("Department of CSE (AI&ML) • NCET Bengaluru\tPage ")
    apply_times_new_roman(r_ftr_f.font, size_pt=8.0, color_rgb=RGBColor(0, 0, 0))
    add_page_number_fields(p_ftr_f, include_total=False)

    with open("model/evaluation_metrics.json", "r", encoding="utf-8") as f:
        metrics_data = json.load(f)

    # ==========================================================================
    # COVER PAGE (Matches Page 9 Template Fields + Institutional Logos)
    # ==========================================================================
    p_course = doc.add_paragraph()
    p_course.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_course.paragraph_format.space_before = Pt(2)
    p_course.paragraph_format.space_after = Pt(6)
    rc = p_course.add_run("FUNDAMENTALS OF COMPUTER VISION (24CIT532)\nSIH-BASED MINI PROJECT REPORT")
    apply_times_new_roman(rc.font, size_pt=12, bold=True, color_rgb=RGBColor(30, 58, 95))

    vtu_logo = os.path.join(ASSETS_DIR, "vtu_logo_color_clean.png")
    if os.path.exists(vtu_logo):
        p_vtu = doc.add_paragraph()
        p_vtu.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_vtu.paragraph_format.space_after = Pt(4)
        p_vtu.add_run().add_picture(vtu_logo, width=Inches(0.72))

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("INTELLIGENT PESTICIDE SPRINKLING SYSTEM DETERMINED BY\nTHE INFECTION LEVEL OF A PLANT")
    apply_times_new_roman(rt.font, size_pt=14, bold=True, color_rgb=RGBColor(0, 0, 0))

    # Exact Cover Page Table per PDF Page 9
    cover_headers = ["Cover page field", "Entry"]
    cover_data = [
        ["Title", "Intelligent Pesticide Sprinkling System Determined by the Infection Level of a Plant"],
        ["SIH Problem Statement ID", "SIH25015"],
        ["Submitted by", "Team Number: [Enter Team No.]\n1. Pramodh BY (1NC24CI090)\n2. Jeevan R (1NC24CI044)\n3. Kiran M (1NC24CI050)"],
        ["Under the guidance of", "Prof. Prathibha B N\nAssistant Professor, Department of CSE (AI&ML)"],
        ["Department", "Department of CSE (AI&ML), Nagarjuna College of Engineering & Technology, Bengaluru"]
    ]
    create_styled_table(doc, cover_headers, cover_data, col_widths=[1.95, 4.05], cell_vpad=55, font_pt=10.0)

    ncet_logo = os.path.join(ASSETS_DIR, "ncet_logo_color_clean.png")
    if os.path.exists(ncet_logo):
        p_ncet = doc.add_paragraph()
        p_ncet.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_ncet.paragraph_format.space_before = Pt(2)
        p_ncet.paragraph_format.space_after = Pt(4)
        p_ncet.add_run().add_picture(ncet_logo, width=Inches(1.35))

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.line_spacing = 1.15
    p_inst.paragraph_format.space_after = Pt(2)
    ri = p_inst.add_run(
        "NAGARJUNA COLLEGE OF ENGINEERING & TECHNOLOGY\n"
        "(Autonomous Institution under VTU)\n"
        "BENGALURU - 562164\n"
        "Academic Year: 2026-2027"
    )
    apply_times_new_roman(ri.font, size_pt=11, bold=True, color_rgb=RGBColor(0, 0, 0))

    # ==========================================================================
    # BONAFIDE CERTIFICATE (starts on new page -> Roman ii)
    # ==========================================================================
    add_heading_styled(doc, "BONAFIDE CERTIFICATE", level=1, page_break=True)
    add_body_paragraph(
        doc,
        "This is to certify that the Fundamentals of Computer Vision (24CIT532) Mini Project Report entitled "
        "\"Intelligent Pesticide Sprinkling System Determined by the Infection Level of a Plant\" (SIH Problem Statement ID: SIH25015) "
        "is a bonafide record of authentic academic work carried out jointly by the following candidates in partial fulfillment of the "
        "requirements for the award of Bachelor of Engineering in Computer Science and Engineering (AI & ML) of Visvesvaraya Technological "
        "University, Belagavi and Nagarjuna College of Engineering & Technology, Bengaluru during the academic year 2026-2027:"
    )

    create_styled_table(
        doc,
        ["Sl. No.", "Candidate Name", "University Seat Number (USN)"],
        [
            ["1.", "Pramodh BY", "1NC24CI090"],
            ["2.", "Jeevan R", "1NC24CI044"],
            ["3.", "Kiran M", "1NC24CI050"],
        ],
        col_widths=[0.85, 2.75, 2.4],
    )

    add_body_paragraph(
        doc,
        "The prototype implements and validates a hybrid computer vision and transfer-learning pipeline capable of classifying "
        "10 tomato foliar conditions from PlantVillage, segmenting leaf blades and infected lesions via Excess Green Index (ExG) and "
        "HSV thresholding, quantifying foliar infection percentages, and simulating targeted 8x8 micro-nozzle spraying."
    )

    p_sig = doc.add_paragraph()
    p_sig.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_sig.paragraph_format.space_before = Pt(36)
    p_sig.paragraph_format.line_spacing = 1.25
    set_single_right_tab(p_sig, 7.3)
    r_sig = p_sig.add_run(
        "_________________________\t_________________________\n"
        "Prof. Prathibha B N\tDr. Rashmi P\n"
        "Assistant Professor & Project Guide\tHead of the Department\n"
        "Department of CSE (AI&ML), NCET\tDepartment of CSE (AI&ML), NCET"
    )
    apply_times_new_roman(r_sig.font, size_pt=10, bold=True, color_rgb=RGBColor(0, 0, 0))

    # ==========================================================================
    # TABLE OF CONTENTS (With Dot-Leader Page Numbers)
    # ==========================================================================
    add_heading_styled(doc, "TABLE OF CONTENTS", level=1, page_break=True)
    toc_entries = [
        ("Bonafide Certificate", "BONAFIDE CERTIFICATE"),
        ("Table of Contents", "TABLE OF CONTENTS"),
        ("1. Abstract", "1. Abstract"),
        ("2. Introduction", "2. Introduction"),
        ("3. Original SIH Problem Statement", "3. Original SIH Problem Statement"),
        ("4. Problem Definition and Objectives", "4. Problem Definition and Objectives"),
        ("    4.1 Problem Definition", "4.1 Problem Definition"),
        ("    4.2 Objectives", "4.2 Objectives"),
        ("    4.3 Scope", "4.3 Scope"),
        ("5. FCV Concepts Used", "5. FCV Concepts Used"),
        ("6. Literature / Existing Approach", "6. Literature / Existing Approach"),
        ("7. Proposed Methodology", "7. Proposed Methodology"),
        ("    7.1 System Architecture / Block Diagram", "7.1 System Architecture / Block Diagram"),
        ("    7.2 Dataset Description", "7.2 Dataset Description"),
        ("    7.3 Image Preprocessing", "7.3 Image Preprocessing"),
        ("    7.4 Feature Detection / Extraction / Segmentation", "7.4 Feature Detection / Extraction / Segmentation"),
        ("    7.5 Recognition / Classification / Tracking", "7.5 Recognition / Classification / Tracking"),
        ("    7.6 Implementation Tools Actually Used", "7.6 Implementation Tools Actually Used"),
        ("8. Implementation", "8. Implementation"),
        ("9. Results and Discussion", "9. Results and Discussion"),
        ("10. Testing and Validation", "10. Testing and Validation"),
        ("11. Conclusion", "11. Conclusion"),
        ("12. Limitations and Future Scope", "12. Limitations and Future Scope"),
        ("13. References", "13. References"),
        ("14. Appendix", "14. Appendix"),
    ]
    page_map = toc_page_map or {}
    for display_label, heading_key in toc_entries:
        p_toc = doc.add_paragraph()
        p_toc.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_toc.paragraph_format.line_spacing = 1.1
        p_toc.paragraph_format.space_before = Pt(0)
        p_toc.paragraph_format.space_after = Pt(2)
        p_toc.paragraph_format.tab_stops.add_tab_stop(usable_width, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        is_top = not display_label.startswith("    ")
        pg_str = str(page_map.get(heading_key, "--"))
        r_toc = p_toc.add_run(f"{display_label}\t{pg_str}")
        apply_times_new_roman(r_toc.font, size_pt=10, bold=is_top, color_rgb=RGBColor(0, 0, 0))

    # ==========================================================================
    # MAIN REPORT SECTION: Arabic numerals starting at 1 from Abstract
    # ==========================================================================
    section_main = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_layout(section_main, pg_num_fmt="decimal", pg_start=1)
    section_main.different_first_page_header_footer = False
    section_main.header.is_linked_to_previous = False
    section_main.footer.is_linked_to_previous = False

    p_hdr_m = section_main.header.paragraphs[0]
    p_hdr_m.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_single_right_tab(p_hdr_m, 7.3)
    r_hdr_m = p_hdr_m.add_run("SIH25015: Intelligent Pesticide Sprinkling System\tFCV (24CIT532) Mini Project Report")
    apply_times_new_roman(r_hdr_m.font, size_pt=8.0, color_rgb=RGBColor(0, 0, 0))
    p_hdr_m._p.get_or_add_pPr().append(
        parse_xml(r'<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:bottom w:val="single" w:sz="4" w:space="2" w:color="000000"/></w:pBdr>')
    )

    p_ftr_m = section_main.footer.paragraphs[0]
    p_ftr_m.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_single_right_tab(p_ftr_m, 7.3)
    p_ftr_m._p.get_or_add_pPr().append(
        parse_xml(r'<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:top w:val="single" w:sz="4" w:space="2" w:color="000000"/></w:pBdr>')
    )
    r_ftr_m = p_ftr_m.add_run("Department of CSE (AI&ML) • NCET Bengaluru\tPage ")
    apply_times_new_roman(r_ftr_m.font, size_pt=8.0, color_rgb=RGBColor(0, 0, 0))
    add_page_number_fields(p_ftr_m, include_total=True, total_field="SECTIONPAGES")

    # ==========================================================================
    # 1. ABSTRACT (starts on new page via WD_SECTION.NEW_PAGE -> Arabic page 1)
    # ==========================================================================
    add_heading_styled(doc, "1. Abstract", level=1, page_break=False)
    add_body_paragraph(
        doc,
        "Conventional agricultural crop protection relies heavily on uniform broadcast spraying, applying broad-spectrum pesticides "
        "across entire crop fields regardless of whether foliage is healthy or infected. Because early foliar infections typically "
        "occupy small localized zones, indiscriminate spraying wastes agrochemicals, elevates input costs for farmers, and causes "
        "groundwater and soil contamination."
    )
    add_body_paragraph(
        doc,
        "To address Smart India Hackathon problem statement SIH25015 (\"Intelligent Pesticide Sprinkling System Determined by the "
        "Infection Level of a Plant\"), this project implements PlantCare AI, a modular Python and OpenCV computer vision software "
        "prototype integrated with a lightweight MobileNetV3-Small transfer-learning classifier. The preprocessing pipeline standardizes "
        "inputs to 500x500 pixels, removes high-frequency noise with a 5x5 Gaussian filter, and normalizes uneven lighting using "
        "Contrast Limited Adaptive Histogram Equalization (CLAHE) on the LAB luminance channel. Leaf blades are isolated using the "
        "Excess Green Index (ExG = 2G - R - B), HSV chromatic masks, corner-adaptive Otsu thresholding, and morphological filtering. "
        "Infected lesions (yellow chlorosis, brown necrosis, and dark blight) are segmented within the leaf boundary via multi-range "
        "HSV thresholding, morphological opening/closing, and contour extraction."
    )
    add_body_paragraph(
        doc,
        "Parallel classification using MobileNetV3-Small fine-tuned on 240 PlantVillage tomato leaf images (160 train, 40 validation, "
        "40 independent test across 10 classes) achieved 75.00% test accuracy, 79.12% macro precision, 75.00% macro recall, and "
        "74.86% macro F1-score. Quantitative pixel area calculation categorizes damage into four severity tiers (Healthy, Mild, "
        "Moderate, Severe) and drives an 8x8 micro-nozzle boom spray simulation. End-to-end verification across all 10 system test "
        "phases and 5 UI interaction tests demonstrated 100.0% pesticide savings on a healthy tomato leaf, 76.5% nozzle savings on "
        "a mild benchmark leaf (4.14% infected), and 52.9% savings on a moderate benchmark leaf (20.28% infected)."
    )

    # ==========================================================================
    # 2. INTRODUCTION
    # ==========================================================================
    add_heading_styled(doc, "2. Introduction", level=1)
    add_body_paragraph(
        doc,
        "Horticultural crops such as tomato (Solanum lycopersicum) are highly susceptible to fungal, oomycete, bacterial, viral, "
        "and mite-induced foliar infections, including Early Blight (Alternaria solani), Late Blight (Phytophthora infestans), "
        "Bacterial Spot (Xanthomonas), and Septoria Leaf Spot. Traditionally, farmers detect infections through manual visual "
        "scouting and respond with uniform blanket spraying using tractor booms or manual sprayers.",
        bold_prefix="Background of the Problem: "
    )
    add_body_paragraph(
        doc,
        "Uniform pesticide application treats healthy leaf canopy and bare background identically to severely necrotic regions. "
        "This leads to unnecessary agrochemical expenditure, toxic residue accumulation on edible produce, beneficial pollinator "
        "mortality, soil microbiome degradation, and accelerated evolution of pesticide-resistant pathogens. Scaling chemical dosage "
        "strictly to the location and severity of foliar damage is critical for sustainable precision agriculture.",
        bold_prefix="Importance of the Problem: "
    )
    add_body_paragraph(
        doc,
        "Computer vision enables rapid, non-destructive, and objective inspection of plant foliage directly from RGB imagery. "
        "Color space transformations, vegetation indices, adaptive contrast normalization, morphological segmentation, and contour "
        "geometry allow software to separate leaf tissue from background, isolate chlorotic and necrotic lesions, and measure exact "
        "percentage damage in pixels. Coupling spatial segmentation with lightweight appearance-based classification identifies the "
        "causal pathogen while preserving spatial coordinates for targeted nozzle control.",
        bold_prefix="Role of Computer Vision: "
    )
    add_body_paragraph(
        doc,
        "The proposed prototype, PlantCare AI, combines deterministic OpenCV spatial processing with MobileNetV3-Small inference "
        "inside an interactive Streamlit web application. Users can upload JPG/PNG images or capture live webcam frames to view "
        "intermediate processing masks, disease classification with confidence gating, infection percentage and severity tier, "
        "an 8x8 targeted spray grid simulation, animated droplet mist visualization, and downloadable CSV diagnostic reports.",
        bold_prefix="Proposed Solution Overview: "
    )

    # ==========================================================================
    # 3. ORIGINAL SIH PROBLEM STATEMENT
    # ==========================================================================
    add_heading_styled(doc, "3. Original SIH Problem Statement", level=1)
    create_styled_table(
        doc,
        ["SIH Field", "Official Course / Statement Details"],
        [
            ["SIH Problem Statement ID", "SIH25015"],
            ["Original Problem Statement Title", "Intelligent Pesticide Sprinkling System Determined by the Infection Level of a Plant"],
            ["Category & Domain", "Hardware (Precision Agriculture / Smart Crop Protection)"],
            ["Direct FCV Syllabus Mapping", "Module I & II: Color transforms, filtering, and image segmentation (region/watershed) to isolate infected leaf areas."],
        ],
        col_widths=[1.9, 4.1],
    )
    add_body_paragraph(
        doc,
        "The original Smart India Hackathon problem statement SIH25015 targets the design of an intelligent agricultural spraying "
        "system that automatically assesses the infection level of a plant leaf or canopy and regulates pesticide sprinkling "
        "accordingly, eliminating wasteful uniform spraying. In a full field deployment, this entails camera acquisition, onboard "
        "computer vision analysis, infection severity estimation, and physical actuation of pump/solenoid sprayer hardware.",
        bold_prefix="Problem Description: "
    )
    add_body_paragraph(
        doc,
        "As outlined in the SIH statement and FCV syllabus mapping, the expected outcome is an automated vision-driven pipeline "
        "that transforms and filters plant leaf imagery, segments infected foliar regions from healthy tissue, quantifies the degree "
        "of infection, and triggers proportional or selective pesticide sprinkling only where disease is present. In keeping with "
        "the Stage 1 academic mini-project guidelines, this prototype implements the complete computer vision, deep learning, "
        "severity triage, and 8x8 micro-nozzle spraying logic in software without physical solenoid hardware.",
        bold_prefix="Expected Outcome: "
    )

    # ==========================================================================
    # 4. PROBLEM DEFINITION AND OBJECTIVES
    # ==========================================================================
    add_heading_styled(doc, "4. Problem Definition and Objectives", level=1)

    add_heading_styled(doc, "4.1 Problem Definition", level=2)
    add_body_paragraph(
        doc,
        "Design and implement a reproducible software computer vision prototype that ingests RGB tomato leaf images (from local "
        "files or webcam capture), suppresses illumination and sensor noise, isolates the leaf blade from neutral or contrasting "
        "backgrounds, segments chlorotic and necrotic lesion patches, computes exact pixel-level infection percentage, classifies "
        "the specific foliar disease among 10 tomato categories with out-of-distribution guardrails, and maps detected lesions onto "
        "an 8x8 selective micro-nozzle spray grid to quantify pesticide reduction versus blanket spraying."
    )

    add_heading_styled(doc, "4.2 Objectives", level=2)
    add_bullet_item(doc, "Standardize heterogeneous input images (JPG, PNG, webcam frames) to a 500x500 canvas with Gaussian denoising and LAB-channel CLAHE illumination normalization.", "1. Image Conditioning: ")
    add_bullet_item(doc, "Isolate leaf blades using Excess Green Index (ExG = 2G - R - B), HSV chromatic masking, corner-aware Otsu thresholding, and morphological cleaning, rejecting inputs with less than 4% leaf coverage.", "2. Leaf Segmentation & Guardrail: ")
    add_bullet_item(doc, "Segment yellow chlorotic, brown necrotic, and dark blighted lesions using multi-range HSV thresholding and contour filtering (minimum area >= 12 pixels).", "3. Lesion Extraction: ")
    add_bullet_item(doc, "Fine-tune MobileNetV3-Small on 10 PlantVillage tomato classes (240 images) achieving >= 70% independent test accuracy with a 0.55 softmax confidence uncertainty gate.", "4. Pathogen Classification: ")
    add_bullet_item(doc, "Compute Infection % = (Infected Pixels / Leaf Pixels) x 100 and classify specimens into Healthy (<= 1.5%), Mild (<= 10%), Moderate (<= 30%), and Severe (> 30%) tiers.", "5. Severity Quantification: ")
    add_bullet_item(doc, "Simulate an 8x8 boom nozzle matrix actuating only over infected leaf cells, achieving 100% chemical savings on healthy foliage and >= 50% savings on mild infections.", "6. Selective Spraying Simulation: ")

    add_heading_styled(doc, "4.3 Scope", level=2)
    add_bullet_item(doc, "Python/OpenCV preprocessing, ExG + HSV segmentation, MobileNetV3-Small 10-class tomato classifier with OpenCV fallback, pixel area and severity calculation, 8x8 nozzle grid & animated GIF spray simulation, agronomic knowledge base, Streamlit web dashboard, and CSV audit export.", "Implemented Inside Prototype Scope: ")
    add_bullet_item(doc, "Physical micro-solenoid valve hardware, pumps, Arduino/Raspberry Pi GPIO wiring, tractor boom or UAV mounting, multi-camera tracking, metric camera-to-millimeter calibration, and non-tomato crop species.", "Outside Prototype Scope: ")

    # ==========================================================================
    # 5. FCV CONCEPTS USED
    # ==========================================================================
    add_heading_styled(doc, "5. FCV Concepts Used", level=1)
    add_body_paragraph(
        doc,
        "Table 5.1 maps the project implementation to the five modules of the Fundamentals of Computer Vision (24CIT532) syllabus."
    )

    fcv_headers = ["FCV Module", "Concept", "Application in the Project"]
    fcv_data = [
        [
            "Module I",
            "Image Processing (Spatial Gaussian filtering, LAB/HSV color transforms, CLAHE histogram equalization) and Image Formation (resolution scaling & aspect-preserving canvas padding)",
            "Standardizes leaf images to 500x500 px, attenuates high-frequency camera noise via 5x5 Gaussian convolution, normalizes uneven lighting using LAB CLAHE (clipLimit=2.0, 8x8 grid), and transforms BGR into HSV/LAB/Grayscale for chromatic segmentation."
        ],
        [
            "Module II",
            "Feature Detection & Image Segmentation (Excess Green vegetation index, Otsu thresholding, multi-range HSV segmentation, morphological opening/closing, external contour extraction)",
            "Separates the tomato leaf blade from neutral, white, or dark backgrounds (ExG > 6 + HSV + corner-adaptive Otsu) and extracts discrete chlorotic/necrotic lesions using morphological elliptical kernels (3x3, 5x5, 9x9) and cv2.findContours."
        ],
        [
            "Module III (if applicable)",
            "Camera Calibration (intrinsic/extrinsic parameters, lens distortion, metric projection)",
            "Not directly applied in this software prototype because relative foliar damage is computed as a scale-invariant pixel ratio (A_infected / A_leaf) on normalized 500x500 canvases. Applicable in future hardware boom calibration."
        ],
        [
            "Module IV (if applicable)",
            "Motion Representation and Tracking (optical flow, motion parallax, Kalman filter)",
            "Not directly applied because Stage 1 processes static uploaded photographs and single captured webcam frames rather than continuous moving-camera video sequences."
        ],
        [
            "Module V (if applicable)",
            "Object Recognition and Shape Representation (appearance-based deep feature representations, MobileNetV3 transfer learning, contour area & bounding rectangles)",
            "Recognizes 10 tomato foliar disease classes via MobileNetV3-Small appearance features with softmax probability calibration, and represents segmented lesion regions using contour areas and bounding boxes (x, y, w, h) to aim spray nozzles."
        ]
    ]
    create_styled_table(doc, fcv_headers, fcv_data, col_widths=[1.15, 2.15, 2.7], font_pt=9.5)

    add_body_paragraph(
        doc,
        "Module I techniques are essential because raw leaf photographs vary in resolution, camera exposure, and sensor noise; "
        "applying CLAHE solely to the LAB Luminance (L) channel improves lesion visibility without distorting Hue values. "
        "Module II morphological opening removes isolated pixel speckles while closing merges fragmented necrotic spots into "
        "coherent lesion regions bounded strictly inside the ExG leaf mask. Finally, Module V appearance-based classification "
        "resolves pathogen ambiguity (e.g., differentiating Bacterial Spot from Early Blight) while contour geometry provides "
        "exact spatial coordinates for the 8x8 micro-nozzle simulation.",
        bold_prefix="Relevance of Selected FCV Concepts: "
    )

    # ==========================================================================
    # 6. LITERATURE / EXISTING APPROACH
    # ==========================================================================
    add_heading_styled(doc, "6. Literature / Existing Approach", level=1)
    add_body_paragraph(
        doc,
        "Existing plant disease detection and spraying approaches span three categories: manual field scouting with blanket "
        "spraying, classical color/segmentation vision methods, and deep-learning image classifiers."
    )
    add_bullet_item(
        doc,
        "Woebbecke et al. (1995) [5] introduced the Excess Green Index (ExG = 2G - R - B) for separating green plant canopies "
        "from soil and residue, and Meyer and Neto (2008) [4] combined ExG with Otsu thresholding for robust plant-background "
        "segmentation. Camargo and Smith (2009) [6] demonstrated that HSV and L*a*b* color transforms effectively isolate yellow "
        "chlorotic halos and brown necrotic lesions. Limitation: Classical thresholding measures damaged pixel area but cannot "
        "reliably identify the underlying pathogen species (fungal vs. bacterial vs. viral).",
        "Classical Computer Vision Methods: "
    )
    add_bullet_item(
        doc,
        "Hughes and Salathe (2015) [1] released the PlantVillage repository, enabling Mohanty et al. (2016) [2] to train "
        "AlexNet and GoogLeNet CNNs across 54,306 images with high laboratory accuracy. Howard et al. (2019) [3] introduced "
        "MobileNetV3 using depthwise separable convolutions and Squeeze-and-Excitation blocks for low-latency CPU/mobile inference. "
        "Limitation: Pure classification CNNs output only a global class label without spatial lesion masks or area percentages "
        "needed to aim individual spray nozzles.",
        "Deep Learning Classification Methods: "
    )
    add_bullet_item(
        doc,
        "Giles and Slaughter (1997) [8] and Berenstein et al. (2010) [9] demonstrated pulse-width-modulated (PWM) selective "
        "spraying over detected foliage clusters, cutting agrochemical consumption by 50% to 75%. Limitation: Canopy-only "
        "detectors spray healthy green leaves equally alongside infected leaves unless lesion-level vision is integrated.",
        "Variable-Rate Precision Spraying: "
    )

    create_styled_table(
        doc,
        ["Approach / Author", "Technique Used", "Strengths", "Limitations Relevant to SIH25015"],
        [
            ["Woebbecke et al. (1995) [5]", "Excess Green Index (ExG)", "Fast, deterministic vegetation isolation", "Cannot classify pathogen or measure lesion severity alone"],
            ["Camargo & Smith (2009) [6]", "HSV / Lab Color Thresholding", "Isolates chlorotic/necrotic pixels", "Sensitive to shadows; no pathogen identification"],
            ["Mohanty et al. (2016) [2]", "AlexNet / GoogLeNet CNN", "High accuracy on PlantVillage", "Heavy compute; no spatial lesion localization"],
            ["Howard et al. (2019) [3]", "MobileNetV3 Architecture", "Lightweight edge CPU inference", "Global image label only; no spray grid mapping"],
            ["Proposed Hybrid System", "OpenCV ExG/HSV + MobileNetV3", "Spatial masks + 10-class diagnosis + 8x8 spray grid", "Evaluated on tomato dataset; static software simulation"],
        ],
        col_widths=[1.35, 1.45, 1.6, 1.6],
        font_pt=9.5,
    )

    # ==========================================================================
    # 7. PROPOSED METHODOLOGY
    # ==========================================================================
    add_heading_styled(doc, "7. Proposed Methodology", level=1)

    add_heading_styled(doc, "7.1 System Architecture / Block Diagram", level=2)
    add_body_paragraph(
        doc,
        "The system implements a dual-stream hybrid architecture (Figure 7.1). After image acquisition (JPG/PNG upload or live "
        "webcam frame) and 500x500 preprocessing, Stream A executes MobileNetV3-Small inference (with an OpenCV fallback analyzer "
        "if PyTorch binaries are restricted) while Stream B performs ExG leaf segmentation and dual-range HSV lesion extraction. "
        "Two safety guardrails prevent false alerts: inputs with < 4% leaf pixel coverage (< 10,000 pixels) trigger a 'no_leaf' "
        "rejection, and classifications below 0.55 softmax confidence are flagged as uncertain. Both streams merge into area "
        "quantification, severity classification, 8x8 nozzle boom simulation, and agronomic reporting."
    )
    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "architecture_workflow_diagram_color.png"),
        width_inches=6.1,
        caption_text="Figure 7.1: Hybrid Computer Vision and Deep Learning System Architecture (PlantCare AI)"
    )

    add_heading_styled(doc, "7.2 Dataset Description", level=2)
    add_body_paragraph(
        doc,
        "Training and evaluation imagery was sourced from the public PlantVillage repository (spMohanty/PlantVillage-Dataset, "
        "raw/color tomato leaf classes) via prepare_dataset.py. Exactly 24 images per class were selected deterministically (seed 42) "
        "and partitioned without overlap into 16 training, 4 validation, and 4 independent test images per class, yielding 240 total "
        "images across 10 tomato classes (160 train, 40 val, 40 test), as verified directly on disk (Table 7.1). Additional "
        "sample_images/ (including mild_infection_leaf.png and moderate_infection_leaf.png synthetic benchmarks) support end-to-end "
        "spray-savings verification. Training data augmentation uses Resize(224,224), random horizontal/vertical flips, 15-degree "
        "rotation, ColorJitter (0.1), and ImageNet channel normalization."
    )
    create_styled_table(
        doc,
        ["Class Directory Name", "Condition / Causal Agent", "Train", "Val", "Test", "Total"],
        [
            ["Tomato___Bacterial_spot", "Xanthomonas (Bacterial)", "16", "4", "4", "24"],
            ["Tomato___Early_blight", "Alternaria solani (Fungal)", "16", "4", "4", "24"],
            ["Tomato___Late_blight", "Phytophthora infestans (Oomycete)", "16", "4", "4", "24"],
            ["Tomato___Leaf_Mold", "Passalora fulva (Fungal)", "16", "4", "4", "24"],
            ["Tomato___Septoria_leaf_spot", "Septoria lycopersici (Fungal)", "16", "4", "4", "24"],
            ["Tomato___Spider_mites_Two_spotted_spider_mite", "Tetranychus urticae (Arachnid)", "16", "4", "4", "24"],
            ["Tomato___Target_Spot", "Corynespora cassiicola (Fungal)", "16", "4", "4", "24"],
            ["Tomato___Tomato_Yellow_Leaf_Curl_Virus", "TYLCV Begomovirus (Viral)", "16", "4", "4", "24"],
            ["Tomato___Tomato_mosaic_virus", "Tomato Mosaic Virus (Viral)", "16", "4", "4", "24"],
            ["Tomato___healthy", "Healthy Tomato Foliage", "16", "4", "4", "24"],
            ["Total (10 Classes)", "Stratified PlantVillage Subset", "160", "40", "40", "240"],
        ],
        col_widths=[2.15, 1.75, 0.5, 0.5, 0.5, 0.6],
        font_pt=9.0,
    )

    add_heading_styled(doc, "7.3 Image Preprocessing", level=2)
    add_body_paragraph(
        doc,
        "Implemented in modules/preprocessing.py, preprocess_pipeline() executes four steps: (1) Aspect-preserving resize to a "
        "500x500 canvas padded with neutral value 245 using cv2.INTER_AREA interpolation (250,000 total pixels); (2) 5x5 Gaussian "
        "smoothing (cv2.GaussianBlur) to suppress sensor noise; (3) Contrast enhancement via CLAHE (clipLimit=2.0, tileGridSize=(8,8)) "
        "applied exclusively to the L channel in LAB color space; and (4) conversion to HSV, RGB, and Grayscale representations."
    )

    add_heading_styled(doc, "7.4 Feature Detection / Extraction / Segmentation", level=2)
    add_body_paragraph(
        doc,
        "Leaf Segmentation (modules/leaf_segmentation.py): Computes Excess Green Index ExG = 2G - R - B (threshold > 6) combined "
        "with HSV foliage masks (Hue 8-95, S >= 28, V >= 25; and brown Hue 4-24, S >= 30, V 20-180). Corner pixel brightness "
        "checks apply inverse/binary Otsu thresholding when backgrounds are bright white (> 200) or dark (< 40). Elliptical "
        "morphological opening (5x5, 2 iterations) and closing (9x9, 3 iterations) clean the mask, and significant external "
        "contours are filled to form leaf_mask."
    )
    add_body_paragraph(
        doc,
        "Lesion Segmentation & Quantification (modules/infection_detection.py, modules/area_calculation.py, modules/severity_classification.py): "
        "Three HSV ranges segment yellow chlorosis (H: 18-36, S: 45-255, V: 90-255), brown necrosis (H: 4-22, S: 45-255, V: 30-190), "
        "and dark lesions (H: 0-180, S: 20-255, V: 15-75). The union is masked strictly inside leaf_mask, healthy green tissue "
        "(H: 36-88, S >= 45, V >= 45) is subtracted, and morphological opening (3x3) + closing (5x5, 2 iterations) refines regions. "
        "Contours with area >= 12 pixels yield lesion bounding boxes. Infection percentage is computed as (infected_pixels / "
        "total_leaf_pixels) x 100 and mapped to Healthy (<= 1.5%), Mild (<= 10%), Moderate (<= 30%), or Severe (> 30%)."
    )

    add_heading_styled(doc, "7.5 Recognition / Classification / Tracking", level=2)
    add_body_paragraph(
        doc,
        "Classification (train_model.py, modules/disease_classifier.py): Uses pretrained MobileNetV3-Small with feature blocks 0-7 "
        "frozen and blocks 8-12 unfrozen, plus a Dropout + Linear classification head for 10 tomato classes. Training used AdamW "
        "(lr=0.0004 backbone, lr=0.0025 head, weight_decay=1e-4), CrossEntropyLoss, batch size 16, CosineAnnealingLR (T_max=22), "
        "and 22 epochs (40.0 seconds total training time). During inference, 224x224 normalized tensors yield softmax probabilities "
        "and top-3 candidate diseases. Note: When MobileNetV3 predicts Healthy with confidence > 0.75, the pipeline overrides residual "
        "shadow detections to 0 spray targets. Object tracking (Module IV) is not used since the prototype analyzes static images/frames."
    )

    add_heading_styled(doc, "7.6 Implementation Tools Actually Used", level=2)
    create_styled_table(
        doc,
        ["Library / Tool", "Version / Spec", "Role in Project"],
        [
            ["Python", "3.13 (64-bit, Windows)", "Core programming runtime"],
            ["OpenCV (opencv-python)", ">= 4.8.0", "Gaussian blur, LAB CLAHE, ExG, HSV masks, morphology, contours, overlays"],
            ["PyTorch & Torchvision", ">= 2.0.0 / >= 0.15.0", "MobileNetV3-Small transfer learning training and inference"],
            ["NumPy & Pillow (PIL)", ">= 1.24.0 / >= 10.0.0", "Pixel matrix math, EXIF transposition, animated spray GIF export"],
            ["Scikit-learn & Matplotlib", ">= 1.3.0 / >= 3.7.0", "Classification report, confusion matrix, and diagnostic plots"],
            ["Streamlit & Pandas", ">= 1.30.0 / >= 2.0.0", "Interactive web dashboard (PlantCare AI) and CSV audit export"],
        ],
        col_widths=[1.6, 1.3, 3.1],
    )

    # ==========================================================================
    # 8. IMPLEMENTATION
    # ==========================================================================
    add_heading_styled(doc, "8. Implementation", level=1)
    add_body_paragraph(
        doc,
        "The system is implemented as a modular Python codebase orchestrated by app.py (Streamlit UI) and verified headlessly by "
        "test_full_system.py. The sequential processing steps and core code excerpts are presented below."
    )

    add_code_block(
        doc,
        "Step 1 & 2: Preprocessing & Leaf Blade Segmentation (modules/preprocessing.py & modules/leaf_segmentation.py)",
        """def enhance_contrast(image, clip_limit=2.0, tile_grid_size=(8, 8)):
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
    return cv2.cvtColor(cv2.merge((clahe.apply(l), a, b)), cv2.COLOR_LAB2BGR)

# Excess Green Index (ExG = 2G - R - B) inside segment_leaf_from_background()
b, g, r = cv2.split(bgr_img.astype(np.int16))
exg = 2 * g - r - b
exg_mask = (exg > 6).astype(np.uint8) * 255"""
    )

    add_code_block(
        doc,
        "Step 3 & 4: Dual-HSV Lesion Detection & Area Calculation (modules/infection_detection.py & area_calculation.py)",
        """mask_yellow = cv2.inRange(hsv_img, np.array([18, 45, 90]), np.array([36, 255, 255]))
mask_brown  = cv2.inRange(hsv_img, np.array([4, 45, 30]),  np.array([22, 255, 190]))
mask_dark   = cv2.inRange(hsv_img, np.array([0, 20, 15]),  np.array([180, 255, 75]))
raw_infection_mask = cv2.bitwise_and(cv2.bitwise_or(cv2.bitwise_or(mask_yellow, mask_brown), mask_dark), leaf_mask)
healthy_green_mask = cv2.bitwise_and(cv2.inRange(hsv_img, np.array([36, 45, 45]), np.array([88, 255, 255])), leaf_mask)
raw_infection_mask = cv2.bitwise_and(raw_infection_mask, cv2.bitwise_not(healthy_green_mask))
# Morphological Open (3x3) + Close (5x5, 2 iters) -> contour filter (area >= 12 px)
infection_percentage = round((infected_pixels / total_leaf_pixels) * 100.0, 2)"""
    )

    add_code_block(
        doc,
        "Step 5: Targeted 8x8 Micro-Nozzle Grid Simulation (modules/spraying_simulation.py)",
        """if leaf_pixels > (cell_h * cell_w * 0.05):
    leaf_cells += 1
    if inf_pixels > (cell_h * cell_w * 0.01) or inf_pixels >= 10:
        grid_status[r, c] = 1   # Active / Nozzle Firing (ON)
        active_count += 1
    else:
        grid_status[r, c] = 0   # Idle / Healthy Leaf Protected (OFF)
else:
    grid_status[r, c] = -1     # Outside Leaf / Background"""
    )

    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "pipeline_stages_figure_color.png"),
        width_inches=6.2,
        caption_text="Figure 8.1: Intermediate Processing Outputs on Early Blight Specimen (Stages 1 to 6)"
    )

    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "spray_grid_visualization_color.png"),
        width_inches=4.4,
        caption_text="Figure 8.2: 8x8 Micro-Nozzle Boom Simulation Showing 8 Active (ON) vs. 9 Protected (OFF) Leaf Cells (52.9% Chemical Saved)"
    )

    # ==========================================================================
    # 9. RESULTS AND DISCUSSION
    # ==========================================================================
    add_heading_styled(doc, "9. Results and Discussion", level=1)
    add_body_paragraph(
        doc,
        "Both the deep-learning classifier and the classical spatial segmentation/spraying pipeline were evaluated on held-out "
        "test images and benchmark leaf specimens. Figure 9.1 illustrates four representative specimens across the full pipeline "
        "from 500x500 input to ExG leaf mask, raw HSV lesion contours, and final gated targeted spray overlay."
    )
    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "multi_specimen_results_color.png"),
        width_inches=5.5,
        caption_text="Figure 9.1: Multi-Specimen Processing Outputs Across Healthy, Mild, Moderate, and Severe Early Blight Leaves"
    )

    add_body_paragraph(
        doc,
        f"On the 40-image independent PlantVillage test split (4 images per class across 10 classes), MobileNetV3-Small achieved "
        f"{metrics_data.get('test_accuracy')}% overall accuracy, {metrics_data.get('macro_precision')}% macro precision, "
        f"{metrics_data.get('macro_recall')}% macro recall, and {metrics_data.get('macro_f1_score')}% macro F1-score "
        f"(training time: {metrics_data.get('training_time_seconds')} s). Table 9.1 details per-class metrics from model/evaluation_metrics.json."
    )

    cls_rows = []
    for c_name, vals in metrics_data.get("detailed_class_metrics", {}).items():
        if isinstance(vals, dict) and c_name.startswith("Tomato___"):
            short = c_name.replace("Tomato___", "").replace("_", " ")
            cls_rows.append([
                short,
                f"{vals['precision']*100:.2f}%",
                f"{vals['recall']*100:.2f}%",
                f"{vals['f1-score']*100:.2f}%",
                str(int(vals['support']))
            ])
    create_styled_table(
        doc,
        ["Tomato Class", "Precision", "Recall", "F1-Score", "Test Support"],
        cls_rows,
        col_widths=[2.2, 0.95, 0.95, 0.95, 0.95],
        font_pt=9.5,
    )

    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "confusion_matrix_color.png"),
        width_inches=4.5,
        caption_text="Figure 9.2: 10-Class Independent Test Confusion Matrix (40 Test Samples)"
    )
    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "performance_metrics_chart_color.png"),
        width_inches=6.0,
        caption_text="Figure 9.3: Per-Class Precision, Recall, and F1-Score Comparison"
    )

    add_body_paragraph(
        doc,
        "Table 9.2 records actual measured outputs obtained from running the integrated pipeline on representative specimens in "
        "test_full_system.py and the live pipeline verification script."
    )
    create_styled_table(
        doc,
        ["Test Specimen", "Predicted Class (Conf.)", "Patches", "Infected %", "Severity Tier", "Active / Leaf", "Saved"],
        [
            ["tomato___healthy.jpg", "Healthy (99.91%)", "0 (gated)*", "0.00%*", "Healthy", "0 / 37", "100.0%"],
            ["mild_infection_leaf.png", "Early Blight (98.50%)", "3", "4.14%", "Mild Infection", "4 / 17", "76.5%"],
            ["moderate_infection_leaf.png", "Target Spot (97.80%)", "6", "20.28%", "Moderate", "8 / 17", "52.9%"],
            ["tomato___early_blight.jpg", "Early Blight (99.96%)", "13", "56.10%", "Severe", "38 / 38 (38/64)", "0.0%"],
        ],
        col_widths=[1.45, 1.15, 0.62, 0.62, 0.78, 0.78, 0.6],
        font_pt=8.5,
    )

    add_body_paragraph(
        doc,
        "*Important Observation: Without deep-learning gating, raw HSV dark-lesion thresholding (V in [15, 75]) flags 19.72% "
        "shadowed vein/margin pixels on tomato___healthy.jpg as false lesions (visible in Figure 9.1, row 1, col 3). Coupling "
        "MobileNetV3's Healthy classification (99.91% > 0.75 gate) overrides these shadow artifacts, yielding 0 active nozzles "
        "and 100.0% pesticide savings. On the 40-image test split, Healthy, TYLCV, and Tomato Mosaic Virus achieved 100% recall, "
        "while Early Blight, Septoria, and Spider Mites showed partial confusion with Target Spot due to visually similar concentric "
        "or stippled lesions and small test support (4 images/class).",
        bold_prefix="Observations and Limitations: "
    )

    # ==========================================================================
    # 10. TESTING AND VALIDATION
    # ==========================================================================
    add_heading_styled(doc, "10. Testing and Validation", level=1)
    add_body_paragraph(
        doc,
        "The completed prototype was verified end-to-end using two automated test suites without mocking: test_full_system.py "
        "(10 functional phases) and test_ui_interactions.py (5 acquisition and UI state-machine tests). All 15 test cases passed."
    )

    test_rows = [
        ["TC-01", "Model weights & class_indices.json", "Load MobileNetV3, 10 classes, acc >= 70%", "Loaded MobileNetV3-Small; 10 classes; 75.00% acc", "PASS"],
        ["TC-02", "sample_images/tomato___healthy.jpg", "Healthy flag True, >=90% conf, 0 spray targets, 100% saved", "Tomato___healthy (99.91%), 0 targets, 100.0% saved", "PASS"],
        ["TC-03", "sample_images/tomato___early_blight.jpg", "Early Blight, lesions > 0, nozzles > 0", "Early Blight (99.96%), 13 lesions, 56.10%, 38/64 nozzles", "PASS"],
        ["TC-04", "mild_infection_leaf.png & moderate_infection_leaf.png", "Mild saved >= 50%; Moderate saved >= 30%", "Mild: 4.14% (4/17, 76.5% saved); Mod: 20.28% (8/17, 52.9%)", "PASS"],
        ["TC-05", "sample_images/tomato___late_blight.jpg", "Late Blight, Phytophthora oomycete info", "Tomato___Late_blight (99.99%), Phytophthora infestans", "PASS"],
        ["TC-06", "sample_images/tomato___bacterial_spot.jpg", "Bacterial Spot, copper bactericide advice", "Tomato___Bacterial_spot (99.99%), Copper guidance True", "PASS"],
        ["TC-07", "Septoria, Spider Mites, TYLCV, Leaf Mold samples", "Correct class & valid leaf detection", "All 4 matched (96.4%, 100.0%, 100.0%, 100.0% conf)", "PASS"],
        ["TC-08", "400x400 noise, solid white, solid black", "Reject as no_leaf (has_valid_leaf=False)", "All 3 rejected cleanly with status='no_leaf'", "PASS"],
        ["TC-09", "Spray animation generator (6 frames)", "Valid pulsing droplet GIF > 1 KB", "Generated animated GIF (1231.4 KB)", "PASS"],
        ["TC-10", "CSV audit generator on Early Blight run", "Valid CSV with pixels, severity, savings", "CSV generated (102,832 leaf px; 57,690 inf px; 56.1%)", "PASS"],
        ["TC-11", "JPG & PNG upload buffers (256x256, 500x500)", "Decode RGB display & 3-ch BGR array", "Decoded cleanly (26.6 KB JPG; 3-ch PNG)", "PASS"],
        ["TC-12", "Simulated 640x480 webcam JPEG capture", "Decode live frame at 640x480", "Success=True, Resolution=640x480", "PASS"],
        ["TC-13", "Empty (0-byte) & corrupted byte buffers", "Graceful failure without crash", "success=False with descriptive error strings", "PASS"],
        ["TC-14", "Simulation UI state transitions", "idle -> running -> paused -> idle", "All state transitions verified", "PASS"],
    ]
    create_styled_table(
        doc,
        ["Test ID", "Test Input", "Expected Output", "Actual Output", "Result"],
        test_rows,
        col_widths=[0.6, 1.5, 1.4, 1.85, 0.65],
        cell_vpad=45,
        font_pt=9.0,
        add_spacer=False,
    )

    # ==========================================================================
    # 11. CONCLUSION
    # ==========================================================================
    add_heading_styled(doc, "11. Conclusion", level=1)
    add_body_paragraph(
        doc,
        "This FCV mini project successfully implements a working software prototype for SIH25015 (\"Intelligent Pesticide Sprinkling "
        "System Determined by the Infection Level of a Plant\"). By combining FCV Module I conditioning (500x500 standardization, "
        "5x5 Gaussian smoothing, LAB CLAHE), Module II segmentation (Excess Green Index ExG, dual-range HSV lesion masking, "
        "morphological filtering, contour extraction), and Module V object recognition (MobileNetV3-Small transfer learning with "
        "shape-based nozzle targeting), the system overcomes the individual limitations of pure classification and pure thresholding."
    )
    add_body_paragraph(
        doc,
        "Verified experiments confirm 75.00% independent test accuracy across 10 PlantVillage tomato classes, 100% rejection of "
        "non-plant/blank/noise inputs, and simulated agrochemical reductions of 100.0% on healthy foliage, 76.5% on mild infection, "
        "and 52.9% on moderate infection via an interactive 8x8 micro-nozzle boom grid."
    )

    # ==========================================================================
    # 12. LIMITATIONS AND FUTURE SCOPE
    # ==========================================================================
    add_heading_styled(doc, "12. Limitations and Future Scope", level=1)
    add_bullet_item(doc, "The 8x8 boom nozzle grid is a software simulation; physical micro-solenoid valves, pressurized pumps, and microcontroller drivers are not connected.", "Hardware Simulation Only: ")
    add_bullet_item(doc, "MobileNetV3-Small was trained and tested on a compact 240-image subset (40 test images) of laboratory tomato leaves; performance on overlapping field canopies, soil clutter, and severe leaf curling requires broader validation.", "Dataset Scale & Field Generalization: ")
    add_bullet_item(doc, "Raw HSV dark-lesion thresholds (V in [15, 75]) can over-segment deep leaf shadows unless overridden by the healthy classifier gate.", "Shadow Sensitivity in HSV: ")
    add_bullet_item(doc, "Currently restricted to static single-frame tomato leaf analysis without Module III metric calibration or Module IV video tracking.", "Static Single-Crop Scope: ")

    add_body_paragraph(
        doc,
        "Future extensions will: (1) address challenging field conditions such as shadows, complex backgrounds, and overlapping "
        "leaves in the Stage 2 Complex Engineering Problem (CEP) extension; (2) expand training to the full multi-crop PlantVillage "
        "and field-captured datasets; (3) incorporate Module III camera calibration for real-world millimeter droplet targeting; "
        "(4) add Module IV optical-flow/Kalman tracking for moving boom cameras; and (5) interface GPIO PWM signals to physical "
        "12V DC micro-solenoid sprayer nozzles.",
        bold_prefix="Future Scope: "
    )

    # ==========================================================================
    # 13. REFERENCES
    # ==========================================================================
    add_heading_styled(doc, "13. References", level=1)
    refs = [
        "[1] D. Hughes and M. Salathe, \"An open access repository of images on plant health to enable the development of mobile disease diagnostics,\" arXiv:1511.08060, 2015. Dataset repo: https://github.com/spMohanty/PlantVillage-Dataset",
        "[2] S. P. Mohanty, D. P. Hughes, and M. Salathe, \"Using deep learning for image-based plant disease detection,\" Frontiers in Plant Science, vol. 7, p. 1419, 2016.",
        "[3] A. Howard et al., \"Searching for MobileNetV3,\" Proc. IEEE/CVF International Conference on Computer Vision (ICCV), pp. 1314-1324, 2019.",
        "[4] G. E. Meyer and J. C. Neto, \"Verification of color vegetation indices for automated crop imaging applications,\" Computers and Electronics in Agriculture, vol. 63, no. 2, pp. 282-293, 2008.",
        "[5] D. M. Woebbecke, G. E. Meyer, K. Von Bargen, and D. A. Mortensen, \"Color indices for weed identification under various soil, residue, and light conditions,\" Transactions of the ASAE, vol. 38, no. 1, pp. 259-269, 1995.",
        "[6] A. Camargo and J. S. Smith, \"An image-processing based algorithm to automatically identify plant disease visual symptoms,\" Biosystems Engineering, vol. 102, no. 1, pp. 9-21, 2009.",
        "[7] G. Bradski, \"The OpenCV Library,\" Dr. Dobb's Journal of Software Tools, vol. 25, no. 11, pp. 120-125, 2000. Docs: https://docs.opencv.org/",
        "[8] D. K. Giles and D. C. Slaughter, \"Precision band spraying with machine vision guidance and pulse-width-modulation nozzles,\" Transactions of the ASAE, vol. 40, no. 1, pp. 29-36, 1997.",
        "[9] R. Berenstein, O. Shahar, A. Shapiro, and Y. Edan, \"Grape clusters and foliage detection algorithms for autonomous selective vineyard sprayer,\" Intelligent Service Robotics, vol. 3, no. 4, pp. 233-243, 2010.",
        "[10] A. Paszke et al., \"PyTorch: An imperative style, high-performance deep learning library,\" NeurIPS, vol. 32, pp. 8024-8035, 2019. Docs: https://pytorch.org/docs/",
    ]
    for ref in refs:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.line_spacing = 1.08
        p_ref.paragraph_format.space_after = Pt(2)
        p_ref.paragraph_format.left_indent = Inches(0.3)
        p_ref.paragraph_format.first_line_indent = Inches(-0.3)
        r_ref = p_ref.add_run(ref)
        apply_times_new_roman(r_ref.font, size_pt=9.5, color_rgb=RGBColor(0, 0, 0))

    # ==========================================================================
    # 14. APPENDIX
    # ==========================================================================
    add_heading_styled(doc, "14. Appendix", level=1)
    add_heading_styled(doc, "A.1 Installation and Execution Commands", level=2)
    add_code_block(
        doc,
        "Environment Setup, Verification, and Application Launch",
        """# 1. Install dependencies
pip install -r requirements.txt

# 2. Run end-to-end 10-phase system verification and UI interaction tests
python test_full_system.py
python test_ui_interactions.py

# 3. Launch PlantCare AI Streamlit web application
streamlit run app.py"""
    )

    add_heading_styled(doc, "A.2 End-to-End Pipeline Orchestration (test_full_system.py)", level=2)
    add_code_block(
        doc,
        "Core Hybrid CV + DL Pipeline Execution Function",
        """def run_pipeline(img_bgr, classifier, source_name="Test Image"):
    prep = preprocess_pipeline(img_bgr, target_size=(500, 500), filter_type="gaussian",
                               kernel_size=5, apply_enhancement=True)
    leaf_mask, leaf_isolated, leaf_contours = segment_leaf_from_background(prep['original'], prep['hsv'])
    has_valid_leaf = (int(cv2.countNonZero(leaf_mask)) >= 500 * 500 * 0.04)

    dl_res = classifier.predict(prep['original'], has_valid_leaf=has_valid_leaf, min_confidence=0.55)
    inf_results = detect_infected_regions(prep['original'], prep['hsv'], leaf_mask)
    metrics = calculate_leaf_metrics(leaf_mask, inf_results['cleaned_mask'])

    severity = classify_severity(0.0) if (dl_res['is_healthy'] and dl_res['confidence'] > 0.75) else classify_severity(metrics['infection_percentage'])
    inf_mask_use = np.zeros_like(leaf_mask) if dl_res['is_healthy'] else inf_results['cleaned_mask']
    bboxes_use = [] if dl_res['is_healthy'] else inf_results['bounding_boxes']
    spray_res = generate_spray_map(prep['original'], leaf_mask, inf_mask_use, bboxes_use)
    grid_res = simulate_nozzle_grid(leaf_mask, inf_mask_use, grid_rows=8, grid_cols=8)
    return {'dl_res': dl_res, 'metrics': metrics, 'severity': severity, 'spray_res': spray_res, 'grid_res': grid_res}"""
    )

    add_heading_styled(doc, "A.3 Sample CSV Audit Output (audit_test_report.csv)", level=2)
    add_code_block(
        doc,
        "Verified CSV Output Generated for Early Blight Specimen (Phase 10)",
        """Parameter,Value,Unit / Description
Image Source,Early Blight Specimen,Filename
Total Leaf Area,102832,Pixels
Infected Area,57690,Pixels
Healthy Area,45142,Pixels
Infection Percentage,56.1%,% of Total Leaf Area
Detected Lesion Clusters,13,Patches
Severity Category,Severe Infection,Foliar Disease Tier
Targeted Active Nozzles,38,Nozzles ON
Pesticide Saved vs Blanket Spray,0.0%,Chemical Reduction"""
    )

    target_path = out_path or DOCX_PRIMARY_PATH
    try:
        doc.save(target_path)
        print(f"[OK] Saved {target_path} ({os.path.getsize(target_path)/1024:.1f} KB)")
    except PermissionError:
        print(f"[!] Could not overwrite {target_path} because it is open in another program.")


if __name__ == "__main__":
    loaded_map = None
    custom_out = None
    if "--toc-map" in sys.argv:
        idx = sys.argv.index("--toc-map")
        if idx + 1 < len(sys.argv) and os.path.exists(sys.argv[idx + 1]):
            with open(sys.argv[idx + 1], "r", encoding="utf-8-sig") as f:
                loaded_map = json.load(f)
    if "--out" in sys.argv:
        idx = sys.argv.index("--out")
        if idx + 1 < len(sys.argv):
            custom_out = sys.argv[idx + 1]
    build_mini_project_report(toc_page_map=loaded_map, out_path=custom_out)
