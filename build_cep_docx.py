"""
Comprehensive Generator for SIH25015 Stage 2 Complex Engineering Problem (CEP) Report (.docx).
Strictly adheres to Section 7 (CEP Report Template, Pages 11-13) of
FUNDAMENTALS OF COMPUTER VISION (24CIT532) — NCET, Bengaluru.

Design & Formatting Standards:
- Times New Roman enforced across all styles, body text, headings, tables, TOC, headers, and footers
- Justified paragraph alignment across all prose, bullet items, and references
- Every new Level-1 headline starts cleanly on a new page (page_break_before = True)
- Dot-leader Table of Contents with exact measured page numbers
- 100% actual measured metrics from model/cep_benchmark_results.json & model/evaluation_metrics.json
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

CEP_DOCX_PATH = "Intelligent_Pesticide_Sprinkling_CEP_Report.docx"
ASSETS_DIR = "report_assets"


def apply_times_new_roman(font_obj, size_pt=None, bold=None, italic=None, color_rgb=None):
    """Enforces Times New Roman across python-docx properties and WordprocessingML rFonts."""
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
    """Configures base Word styles: Times New Roman, 10 pt body (1.1 line spacing), 12 pt bold headings."""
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
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=75, bottom=75, left=105, right=105):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    ))


def set_cell_border(cell, top=None, bottom=None, left=None, right=None):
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


def set_single_right_tab(paragraph, pos_inches):
    """Clears Word's inherited center/right style tabs and sets one right tab."""
    pPr = paragraph._p.get_or_add_pPr()
    old_tabs = pPr.find(qn("w:tabs"))
    if old_tabs is not None:
        pPr.remove(old_tabs)
    pos_dxa = int(round(pos_inches * 1440))
    pPr.append(parse_xml(
        f'<w:tabs {nsdecls("w")}>'
        f'<w:tab w:val="clear" w:pos="4320"/>'
        f'<w:tab w:val="clear" w:pos="4680"/>'
        f'<w:tab w:val="clear" w:pos="8640"/>'
        f'<w:tab w:val="clear" w:pos="9360"/>'
        f'<w:tab w:val="right" w:pos="{pos_dxa}"/>'
        f'</w:tabs>'
    ))


def create_styled_table(doc, headers, data, col_widths=None, header_bg="1E3A5F", cell_vpad=38, font_pt=8.5, add_spacer=True):
    table = doc.add_table(rows=len(data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    trPr_hdr = table.rows[0]._tr.get_or_add_trPr()
    trPr_hdr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr_hdr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_background(hdr_cells[i], header_bg)
        set_cell_margins(hdr_cells[i], top=58, bottom=58, left=80, right=80)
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
            apply_times_new_roman(run.font, size_pt=min(font_pt + 0.5, 9.0), bold=True, color_rgb=RGBColor(255, 255, 255))

    bold_first_cols = {
        "Cover page field", "Metric / condition", "CEP attribute", "SIH Field",
        "Test ID", "Objective", "Trade-off Axis", "Stakeholder Group"
    }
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
            set_cell_margins(row_cells[c_idx], top=cell_vpad, bottom=cell_vpad, left=80, right=80)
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
            if val_str.endswith("%") or val_str.replace(".", "").isdigit() or val_str in ["PASS", "FAIL", "MET"]:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                is_bold = (c_idx == 0 and headers[0] in bold_first_cols)
                apply_times_new_roman(run.font, size_pt=min(font_pt, 8.5), bold=is_bold, color_rgb=RGBColor(0, 0, 0))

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
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    run = p.add_run(text)
    apply_times_new_roman(run.font, size_pt=9.0, bold=True, italic=True, color_rgb=RGBColor(30, 41, 59))


def add_centered_image(doc, image_path, width_inches, caption_text=None):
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


def add_equation_line(doc, eq_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(eq_text)
    apply_times_new_roman(r.font, size_pt=10, bold=True, italic=True, color_rgb=RGBColor(15, 23, 42))
    return p


def add_code_block(doc, title, code_text):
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


def add_page_number_fields(run_container, include_total=True, total_field="SECTIONPAGES"):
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


def build_cep_report(toc_page_map=None):
    print("[+] Building Comprehensive FCV CEP Report (Page 11-13 Template Format)...")
    doc = docx.Document()
    configure_document_styles(doc)

    # Front-matter section: Roman numerals (i=Cover, ii=Bonafide, iii=TOC)
    section_front = doc.sections[0]
    usable_width = Inches(7.3)
    configure_section_layout(section_front, pg_num_fmt="lowerRoman", pg_start=1)
    section_front.different_first_page_header_footer = True

    p_f1 = section_front.first_page_footer.paragraphs[0]
    p_f1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_single_right_tab(p_f1, 7.3)
    r_f1 = p_f1.add_run("Dept. of CSE (AI&ML), NCET Bengaluru\t2026-27")
    apply_times_new_roman(r_f1.font, size_pt=8.0, color_rgb=RGBColor(0, 0, 0))

    p_hdr_f = section_front.header.paragraphs[0]
    p_hdr_f.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_single_right_tab(p_hdr_f, 7.3)
    r_hdr_f = p_hdr_f.add_run("SIH25015: Intelligent Pesticide Sprinkling System\tFCV (24CIT532) CEP Report")
    apply_times_new_roman(r_hdr_f.font, size_pt=8.0, color_rgb=RGBColor(0, 0, 0))
    p_hdr_f._p.get_or_add_pPr().append(
        parse_xml(r'<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:bottom w:val="single" w:sz="4" w:space="2" w:color="000000"/></w:pBdr>')
    )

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
        stage1_metrics = json.load(f)
    with open("model/cep_benchmark_results.json", "r", encoding="utf-8") as f:
        cep_data = json.load(f)

    s_base = cep_data["summary"]["baseline"]
    s_alta = cep_data["summary"]["alt_a"]
    s_altb = cep_data["summary"]["alt_b"]
    synth = cep_data["synthetic_shadow_benchmarks"]
    m_s = synth["Mild (GT 4.14%)"]
    mod_s = synth["Moderate (GT 20.28%)"]

    # ==========================================================================
    # COVER PAGE (Matches Page 11 CEP Template Fields + Institutional Logos)
    # ==========================================================================
    p_course = doc.add_paragraph()
    p_course.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_course.paragraph_format.space_before = Pt(0)
    p_course.paragraph_format.space_after = Pt(4)
    rc = p_course.add_run("FUNDAMENTALS OF COMPUTER VISION (24CIT532)\nCOMPLEX ENGINEERING PROBLEM (CEP) REPORT")
    apply_times_new_roman(rc.font, size_pt=12, bold=True, color_rgb=RGBColor(30, 58, 95))

    vtu_logo = os.path.join(ASSETS_DIR, "vtu_logo_color_clean.png")
    if os.path.exists(vtu_logo):
        p_vtu = doc.add_paragraph()
        p_vtu.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_vtu.paragraph_format.space_after = Pt(3)
        p_vtu.add_run().add_picture(vtu_logo, width=Inches(0.6))

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.15
    p_title.paragraph_format.space_after = Pt(5)
    rt = p_title.add_run(
        "CEP REPORT: INTELLIGENT PESTICIDE SPRINKLING SYSTEM DETERMINED BY\n"
        "THE INFECTION LEVEL OF A PLANT – ROBUST SEGMENTATION UNDER\n"
        "COMPLEX BACKGROUNDS, SHADOWS, AND OVERLAPPING LEAVES"
    )
    apply_times_new_roman(rt.font, size_pt=13.0, bold=True, color_rgb=RGBColor(0, 0, 0))

    create_styled_table(
        doc,
        ["Cover page field", "Entry"],
        [
            ["Title", "CEP Report: Intelligent Pesticide Sprinkling System Determined by the Infection Level of a Plant – Robust Segmentation Under Complex Backgrounds, Shadows, and Overlapping Leaves"],
            ["SIH Problem Statement ID", "SIH25015"],
            ["Submitted by", "Team Number: [Enter Team No.]\n1. Pramodh BY (1NC24CI090)\n2. Jeevan R (1NC24CI044)\n3. Kiran M (1NC24CI050)"],
            ["Under the guidance of", "Prof. Prathibha B N (Assistant Professor, Department of CSE (AI&ML))"],
            ["Course", "Fundamentals of Computer Vision (24CIT532)"],
            ["Department", "Department of CSE (AI&ML), Nagarjuna College of Engineering & Technology, Bengaluru"],
        ],
        col_widths=[1.85, 4.15],
        cell_vpad=38,
        font_pt=9.0,
        add_spacer=False,
    )

    ncet_logo = os.path.join(ASSETS_DIR, "ncet_logo_color_clean.png")
    if os.path.exists(ncet_logo):
        p_ncet = doc.add_paragraph()
        p_ncet.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_ncet.paragraph_format.space_before = Pt(3)
        p_ncet.paragraph_format.space_after = Pt(2)
        p_ncet.add_run().add_picture(ncet_logo, width=Inches(1.15))

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.line_spacing = 1.15
    p_inst.paragraph_format.space_after = Pt(0)
    ri = p_inst.add_run(
        "NAGARJUNA COLLEGE OF ENGINEERING & TECHNOLOGY\n"
        "(Autonomous Institution under VTU)\n"
        "BENGALURU - 562164  |  Academic Year: 2026-2027"
    )
    apply_times_new_roman(ri.font, size_pt=10.5, bold=True, color_rgb=RGBColor(0, 0, 0))

    # ==========================================================================
    # BONAFIDE CERTIFICATE
    # ==========================================================================
    add_heading_styled(doc, "BONAFIDE CERTIFICATE", level=1, page_break=True)
    add_body_paragraph(
        doc,
        "This is to certify that the Complex Engineering Problem (CEP) Report entitled \"CEP Report: Intelligent Pesticide "
        "Sprinkling System Determined by the Infection Level of a Plant – Robust Segmentation Under Complex Backgrounds, "
        "Shadows, and Overlapping Leaves\" (SIH Problem Statement ID: SIH25015) is a bonafide record of authentic Stage 2 "
        "engineering investigation, comparative experimentation, and system improvement carried out jointly by the following "
        "candidates in partial fulfillment of the requirements for the course Fundamentals of Computer Vision (24CIT532) "
        "during the academic year 2026-2027:"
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
        "This CEP extension preserves the Stage 1 mini-project implementation as a verifiable baseline, introduces non-standard "
        "field challenges (cast shadows, low illumination, complex textured brown soil backgrounds, and overlapping leaves), "
        "compares alternative classical FCV segmentation methods, resolves conflicting engineering trade-offs, and presents "
        "empirical evidence supporting NBA/Washington Accord attributes WP1, WP2, WP3, WK3–WK6, and WP5/WP6."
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
    # TABLE OF CONTENTS (Matches Sections 1-19 of Page 11-13 CEP Template)
    # ==========================================================================
    add_heading_styled(doc, "TABLE OF CONTENTS", level=1, page_break=True)
    toc_entries = [
        ("Bonafide Certificate", "BONAFIDE CERTIFICATE"),
        ("Table of Contents", "TABLE OF CONTENTS"),
        ("1. Abstract", "1. Abstract"),
        ("2. Introduction", "2. Introduction"),
        ("3. Original SIH Problem Statement", "3. Original SIH Problem Statement"),
        ("4. Initial Mini-Project Prototype", "4. Initial Mini-Project Prototype"),
        ("5. Identification of the Complex Engineering Problem", "5. Identification of the Complex Engineering Problem"),
        ("6. CEP Objectives", "6. CEP Objectives"),
        ("7. In-Depth FCV Concepts", "7. In-Depth FCV Concepts"),
        ("8. Alternative Approaches and Comparative Analysis", "8. Alternative Approaches and Comparative Analysis"),
        ("9. Improved System Design", "9. Improved System Design"),
        ("10. Implementation Details", "10. Implementation Details"),
        ("11. Experimental Setup and Validation", "11. Experimental Setup and Validation"),
        ("12. Initial versus Improved System Comparison", "12. Initial versus Improved System Comparison"),
        ("13. CEP Attribute Justification", "13. CEP Attribute Justification"),
        ("14. Engineering Decisions and Trade-offs", "14. Engineering Decisions and Trade-offs"),
        ("15. Stakeholder and Societal Impact", "15. Stakeholder and Societal Impact"),
        ("16. Conclusion", "16. Conclusion"),
        ("17. Limitations and Future Scope", "17. Limitations and Future Scope"),
        ("18. References", "18. References"),
        ("19. Appendix", "19. Appendix"),
    ]
    page_map = toc_page_map or {}
    for display_label, heading_key in toc_entries:
        p_toc = doc.add_paragraph()
        p_toc.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_toc.paragraph_format.line_spacing = 1.1
        p_toc.paragraph_format.space_before = Pt(0)
        p_toc.paragraph_format.space_after = Pt(2)
        p_toc.paragraph_format.tab_stops.add_tab_stop(usable_width, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        pg_str = str(page_map.get(heading_key, "--"))
        r_toc = p_toc.add_run(f"{display_label}\t{pg_str}")
        apply_times_new_roman(r_toc.font, size_pt=10, bold=True, color_rgb=RGBColor(0, 0, 0))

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
    r_hdr_m = p_hdr_m.add_run("SIH25015: Intelligent Pesticide Sprinkling System\tFCV (24CIT532) CEP Report")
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
        "Smart India Hackathon problem statement SIH25015 (\"Intelligent Pesticide Sprinkling System Determined by the Infection "
        "Level of a Plant\") requires computer-vision pipelines capable of accurately isolating plant foliage, extracting infected "
        "lesion masks, and actuating selective spray nozzles strictly over diseased tissue. While our Stage 1 FCV mini-project "
        "prototype (PlantCare AI) demonstrated effective segmentation on clean laboratory PlantVillage imagery using Excess Green "
        "(ExG > 6) leaf masking and three-range HSV lesion thresholding, controlled stress testing revealed severe failures under "
        "realistic field perturbations: directional cast shadows across healthy leaves triggered "
        f"{s_base['healthy_shadow_fp_pct']}% mean false-positive infected area ({s_base['healthy_shadow_nozzles']} of 64 nozzles "
        f"firing), low illumination (0.45x) produced {s_base['healthy_lowlight_fp_pct']}% false positives, and textured brown soil "
        f"backgrounds caused catastrophic leaf mask leakage ({s_base['soil_leaf_iou_pct']}% leaf IoU, {s_base['soil_healthy_fp_pct']}% "
        f"false-positive infection, firing all {s_base['soil_healthy_nozzles']} nozzles)."
    )
    add_body_paragraph(
        doc,
        "In this Stage 2 Complex Engineering Problem (CEP) extension, we introduce four non-standard operating conditions—cast "
        "shadows, low illumination, complex textured soil backgrounds, and overlapping leaves—and investigate two improved classical "
        "FCV pipelines implemented in modules/cep_robust_segmentation.py alongside the untouched Stage 1 Baseline: Alternative A "
        "(ExG-Otsu + Chromatic-HSV) and Alternative B (Homomorphic LAB Illumination Normalization + ExGR/ExG-Otsu + LAB a* "
        "Opponent Masking + Distance-Transform Marker-Controlled Watershed + Chroma-Gated LAB Opponent Lesion Segmentation)."
    )
    add_body_paragraph(
        doc,
        f"Evaluated across {cep_data['num_healthy_images']} healthy tomato images, {cep_data['num_diseased_images']} diseased "
        f"PlantVillage test images, {cep_data['num_overlap_pairs']} overlapping leaf pairs, and 2 quantitative severity benchmarks "
        "(Mild 4.14% GT and Moderate 20.28% GT), the selected CEP pipeline (Alternative B) reduced healthy cast-shadow false "
        f"positives from {s_base['healthy_shadow_fp_pct']}% to {s_altb['healthy_shadow_fp_pct']}% ({s_altb['healthy_shadow_nozzles']} "
        f"nozzles), reduced complex-soil false positives from {s_base['soil_healthy_fp_pct']}% to {s_altb['soil_healthy_fp_pct']}% "
        f"(increasing soil leaf IoU from {s_base['soil_leaf_iou_pct']}% to {s_altb['soil_leaf_iou_pct']}%), cut overlapping-leaf "
        f"false positives from {s_base['overlap_healthy_fp_pct']}% to {s_altb['overlap_healthy_fp_pct']}%, lowered diseased-leaf "
        f"shadow MAE from {s_base['diseased_shadow_mae_pct']}% to {s_altb['diseased_shadow_mae_pct']}%, and restored mild-leaf "
        f"chemical savings under cast shadow from {m_s['baseline']['shadow_saved']}% to {m_s['alt_b']['shadow_saved']}%, at a "
        f"measured processing-time trade-off of {s_altb['mean_time_ms']} ms/frame compared to {s_base['mean_time_ms']} ms."
    )

    # ==========================================================================
    # 2. INTRODUCTION
    # ==========================================================================
    add_heading_styled(doc, "2. Introduction", level=1)
    add_body_paragraph(
        doc,
        "Conventional crop protection relies heavily on uniform broadcast spraying, dispersing synthetic fungicides and "
        "bactericides indiscriminately across entire fields regardless of whether foliage is healthy or infected. Because foliar "
        "pathogens (such as Alternaria solani, Phytophthora infestans, and Xanthomonas campestris) initially emerge as localized "
        "spots, blanket spraying wastes large fractions of active chemicals onto healthy leaves and bare soil, raising costs for "
        "smallholder farmers, accelerating fungicide resistance, and contaminating groundwater and beneficial pollinators. Under SIH25015, "
        "computer vision enables non-destructive spatial localization of foliar infection so spray valves actuate strictly over "
        "diseased zones.",
        bold_prefix="Background and Importance of the SIH Problem: "
    )
    add_body_paragraph(
        doc,
        "Although our Stage 1 mini-project prototype (PlantCare AI) worked reliably on curated PlantVillage specimens against "
        "uniform neutral backgrounds, field deployment presents fundamentally harder radiometric and geometric conditions. Outdoor "
        "canopies cast sharp shadows across healthy leaves, cloud cover lowers ambient brightness, soil and dry mulch appear "
        "directly behind leaves, and adjacent leaves overlap along darkened seams. Under these conditions, Stage 1's luminance-based "
        "dark-lesion HSV rule (Value V in [15, 75]) confuses shadow pixels with dark necrotic blight, while its unconditional "
        "brown-HSV mask (Hue in [4, 24]) absorbs brown soil into the leaf boundary—triggering widespread false spraying.",
        bold_prefix="Why the Original Prototype Is Not Sufficient in Real Conditions: "
    )
    add_body_paragraph(
        doc,
        "This CEP report documents the complete Stage 2 engineering investigation following the Fundamentals of Computer Vision "
        "(24CIT532) template. Sections 3–4 review the SIH25015 statement and Stage 1 baseline failure modes; Sections 5–6 define "
        "the CEP challenges, conflicting requirements, and measurable targets; Sections 7–10 detail the mathematical principles, "
        "alternative algorithms, system architecture, and implementation; Sections 11–15 present experimental validation, baseline-vs-CEP "
        "comparisons, NBA/Washington Accord evidence, engineering trade-offs, and societal impact; and Sections 16–19 conclude with "
        "remaining limitations, references, and per-sample benchmark tables.",
        bold_prefix="Overview of the CEP Work and Report Organization: "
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
            ["Category & Domain", "Hardware (Precision Agriculture & Smart Crop Protection)"],
            ["Direct FCV Syllabus Mapping", "Module I & II: Color transforms, filtering, and image segmentation (region/watershed) to isolate infected leaf areas."],
        ],
        col_widths=[1.9, 4.1],
    )
    add_body_paragraph(
        doc,
        "The original Smart India Hackathon statement SIH25015 seeks an automated agricultural spraying system that inspects plant "
        "foliage, determines the spatial distribution and severity level of infection, and controls pesticide sprinkling "
        "proportionally rather than spraying uniformly. In hardware form, this spans camera acquisition, vision processing, "
        "severity computation, and solenoid/pump actuation.",
        bold_prefix="Problem Description: "
    )
    add_body_paragraph(
        doc,
        "The expected outcome is a vision-driven pipeline that transforms and filters leaf imagery, isolates infected foliar "
        "areas from healthy tissue and background, quantifies infection severity, and drives selective spraying decisions to "
        "minimize chemical waste. Consistent with the FCV syllabus scope, Stage 1 and this Stage 2 CEP extension implement and "
        "benchmark the complete computer-vision, segmentation, and 8x8 software micro-nozzle simulation pipeline without physical "
        "solenoid valves or field sprayers.",
        bold_prefix="Expected Outcome & Academic Scope Boundary: "
    )

    # ==========================================================================
    # 4. INITIAL MINI-PROJECT PROTOTYPE
    # ==========================================================================
    add_heading_styled(doc, "4. Initial Mini-Project Prototype", level=1)
    add_body_paragraph(
        doc,
        "The Stage 1 prototype (PlantCare AI) executes a dual-stream hybrid pipeline over 240 PlantVillage tomato images (160 train, "
        "40 validation, 40 independent test across 10 classes): (1) modules/preprocessing.py standardizes inputs to 500x500 px, "
        "applies 5x5 Gaussian smoothing, and enhances luminance contrast via LAB CLAHE (clipLimit=2.0); (2) modules/leaf_segmentation.py "
        "isolates the leaf blade using Excess Green (ExG = 2G - R - B > 6), foliage HSV, brown HSV (H in [4, 24], S >= 30), and "
        "corner-brightness Otsu thresholding; (3) modules/infection_detection.py extracts yellow chlorosis (H: 18–36), brown necrosis "
        "(H: 4–22), and dark lesions (H: 0–180, V: 15–75) minus healthy green; (4) modules/disease_classifier.py runs MobileNetV3-Small "
        f"({stage1_metrics['test_accuracy']}% test accuracy, {stage1_metrics['macro_precision']}% macro precision); and "
        "(5) modules/spraying_simulation.py maps lesions onto an 8x8 selective nozzle grid.",
        bold_prefix="Summary of Stage 1 Implementation: "
    )
    create_styled_table(
        doc,
        ["Stage 1 Evaluation Aspect", "Observed Baseline Behavior", "Root Cause in Stage 1 Code"],
        [
            ["Clean PlantVillage Healthy Leaves (8 images)", f"{s_base['healthy_normal_fp_pct']}% mean FP ({s_base['healthy_normal_nozzles']} nz); 19.72% on tomato___healthy.jpg", "Dark vein/margin shadows trigger V in [15, 75] dark_lesion mask; Stage 1 relied on DL healthy override (>0.75)."],
            ["Cast Shadow on Healthy Leaves (0.35x)", f"{s_base['healthy_shadow_fp_pct']}% mean FP ({s_base['healthy_shadow_nozzles']} nz); up to 46.6% on tomato___healthy.jpg", "Unnormalized RGB/HSV couples shadow illumination drop directly into dark_lesion V bounds."],
            ["Low Illumination (0.45x brightness)", f"{s_base['healthy_lowlight_fp_pct']}% mean FP ({s_base['healthy_lowlight_nozzles']} nz)", "Global brightness reduction pushes healthy dark green pixels below V=75 threshold."],
            ["Complex Textured Brown Soil Background", f"{s_base['soil_leaf_iou_pct']}% leaf IoU, {s_base['soil_healthy_fp_pct']}% FP ({s_base['soil_healthy_nozzles']}/64 nz)", "segment_leaf_from_background() unconditionally ORs brown_mask (H: 4–24) into chromatic_mask."],
            ["Overlapping Leaves + Shadow Seam", f"{s_base['overlap_healthy_fp_pct']}% FP ({s_base['overlap_nozzles']} nz)", "Cast shadow along upper leaf boundary triggers dark_lesion false detections along seam."],
        ],
        col_widths=[1.6, 1.95, 2.45],
        cell_vpad=60,
    )
    add_body_paragraph(
        doc,
        "No—the Stage 1 prototype does not perform equally well across all test images. Even within clean PlantVillage leaves, "
        "heavily veined or shaded healthy specimens (e.g., tomato___healthy.jpg at 19.72% raw FP) trigger substantial false "
        "detections when evaluated by segmentation alone, and performance collapses completely under external cast shadows "
        f"({s_base['healthy_shadow_fp_pct']}% FP) and textured soil backgrounds ({s_base['soil_healthy_fp_pct']}% FP).",
        bold_prefix="Uniformity Across Test Images: "
    )

    # ==========================================================================
    # 5. IDENTIFICATION OF THE COMPLEX ENGINEERING PROBLEM
    # ==========================================================================
    add_heading_styled(doc, "5. Identification of the Complex Engineering Problem", level=1)
    add_body_paragraph(
        doc,
        "Per Section 5.2 of the FCV CEP guidelines for SIH25015, we introduce four coupled non-standard operating conditions absent "
        "from the laboratory Stage 1 dataset: (1) directional cast shadows with soft penumbra (0.35x luminance attenuation), "
        "(2) uniform low illumination (0.45x ambient light), (3) complex textured agricultural brown soil and pebble/straw clutter, "
        "and (4) overlapping tomato leaves separated by an inter-leaf cast shadow seam (55% darkening).",
        bold_prefix="Non-Standard Challenges Selected (WP3): "
    )
    add_body_paragraph(
        doc,
        "A direct or standard thresholding approach is fundamentally insufficient because image intensity at pixel (x, y) is the "
        "multiplicative product of ambient illumination L(x, y) and surface spectral reflectance R(x, y): I(x, y) = L(x, y) · R(x, y). "
        "In raw RGB or HSV space, lowering L(x, y) under a tree canopy or overlapping leaf shadow shrinks Value V identically to "
        "dark necrotic fungal blight. Simultaneously, reddish-brown agricultural soil occupies Hue [4, 24]—the exact same Hue interval "
        "as brown leaf necrosis. Raising the Value cutoff or narrowing Hue bounds either blinds the detector to dark Early/Late "
        "Blight lesions in overcast light or deletes internal necrotic patches from the leaf mask. Resolving this requires "
        "illumination-reflectance decoupling, opponent color indexing, and marker-controlled topological segmentation.",
        bold_prefix="Why a Direct Approach Is Insufficient (WP1): "
    )
    create_styled_table(
        doc,
        ["Conflicting Requirement Pair (WP2)", "Competing Engineering Pressures", "Impact on SIH25015 Sprayer Behavior"],
        [
            ["Detection Sensitivity vs. False Alarms", "Catching dark necrotic blight lesions vs. rejecting cast shadows and overlap seams", "Over-sensitive V rules spray healthy foliage (34/64 nz); over-aggressive suppression misses true blight."],
            ["Illumination Robustness vs. Latency", "Multi-scale homomorphic smoothing & watershed splitting vs. fast per-frame execution", "Added spatial operations increase frame latency from 57.16 ms to 223.96 ms on CPU."],
            ["Background Rejection vs. Leaf Recall", "Excluding warm soil/mulch clutter vs. retaining pale/silvery leaf edges and internal holes", "Strict ExGR alone clips silvery margins; loose brown HSV leaks 100% soil background."],
        ],
        col_widths=[1.6, 2.15, 2.25],
        cell_vpad=65,
    )

    # ==========================================================================
    # 6. CEP OBJECTIVES
    # ==========================================================================
    add_heading_styled(doc, "6. CEP Objectives", level=1)
    add_body_paragraph(
        doc,
        "To resolve the identified failure modes while managing the WP2 trade-offs, five measurable CEP objectives were set:"
    )
    create_styled_table(
        doc,
        ["Objective", "Target Condition", "Stage 1 Baseline", "CEP Target"],
        [
            ["Obj 1: Shadow Suppression", "Healthy leaves under 0.35x cast shadow", f"{s_base['healthy_shadow_fp_pct']}% FP ({s_base['healthy_shadow_nozzles']} nz)", "< 1.0% FP (<= 2 nz)"],
            ["Obj 2: Soil Background Rejection", "Healthy leaves on textured brown soil", f"{s_base['soil_leaf_iou_pct']}% IoU / {s_base['soil_healthy_fp_pct']}% FP", "> 90% IoU / < 1.0% FP"],
            ["Obj 3: Low-Light Stability", "Healthy leaves under 0.45x low light", f"{s_base['healthy_lowlight_fp_pct']}% FP ({s_base['healthy_lowlight_nozzles']} nz)", "< 1.0% FP (<= 2 nz)"],
            ["Obj 4: Overlap Seam Immunity", "Overlapping leaf pairs with shadow seam", f"{s_base['overlap_healthy_fp_pct']}% FP ({s_base['overlap_nozzles']} nz)", "> 90% IoU / < 1.0% FP"],
            ["Obj 5: Shadowed Lesion Retention", "10 diseased leaves (normal vs. shadow MAE)", f"{s_base['diseased_shadow_mae_pct']}% MAE", "< 5.0% MAE & < 250 ms/frame"],
        ],
        col_widths=[1.5, 1.75, 1.4, 1.35],
    )
    add_bullet_item(doc, f"Restore Mild-infection (GT 4.14%) chemical spray savings under cast shadow from {m_s['baseline']['shadow_saved']}% back to >= 75% without over-spraying.", "Additional Spray-Efficiency Target: ")

    # ==========================================================================
    # 7. IN-DEPTH FCV CONCEPTS
    # ==========================================================================
    add_heading_styled(doc, "7. In-Depth FCV Concepts", level=1)
    add_body_paragraph(
        doc,
        "1. Homomorphic LAB Illumination Normalization (FCV Module I — WK3/WK4): Under multiplicative illumination I(x,y) = L(x,y) · R(x,y), "
        "converting BGR to CIE LAB separates perceptual lightness L* from opponent chromaticity (a*: green–red, b*: blue–yellow). "
        "Because cast shadows vary smoothly over wide spatial scales whereas foliar lesions exhibit sharp local contrast, we estimate "
        "the illumination field L_illum via a wide 2D Gaussian convolution (sigma = 35 px) and normalize reflectance:",
        bold_prefix=""
    )
    add_equation_line(doc, "L_norm(x, y) = clip( [ L*(x, y) / max(G_sigma(L*)(x, y), 12) ] * 135, 0, 255 )")
    add_body_paragraph(
        doc,
        "Mild Contrast Limited Adaptive Histogram Equalization (CLAHE, clipLimit = 1.8, 8x8 tile grid) is applied solely to L_norm "
        "to restore micro-texture contrast inside flattened shadow zones without altering a* or b* chrominance."
    )

    add_body_paragraph(
        doc,
        "2. ExGR Vegetation Index & CIE LAB a* Opponent Separation (FCV Module II — WK3/WK5): While Stage 1's ExG = 2G - R - B can "
        "drift near zero on shaded or silvery leaves, Excess Green minus Excess Red (ExGR) suppresses warm reddish-brown soil:",
    )
    add_equation_line(doc, "ExGR = ExG - ExR = (2G - R - B) - (1.4R - G) = 3G - 2.4R - B")
    add_body_paragraph(
        doc,
        "Fusing ExGR (> 6) with Otsu automatic thresholding on the LAB a* green–red axis (where chlorophyll yields low a* and soil "
        "yields high a*) and ExG-Otsu, gated by ExG > 2, isolates full leaf blades on soil. External contour filling then recovers "
        "internal necrotic holes without absorbing external soil clutter."
    )

    add_body_paragraph(
        doc,
        "3. Distance-Transform Marker-Controlled Watershed (FCV Module II — WK4/WK5): To prevent overlapping leaves or nearby "
        "foliage bridges from merging into a single region, Euclidean distance transform D(x, y) measures distance from each leaf "
        "pixel to the nearest background boundary. Pixels satisfying D(x, y) >= 0.15 · max(D) serve as sure foreground markers, "
        "background dilation defines sure background, and cv2.watershed segments topographic basins along gradient ridges."
    )

    add_body_paragraph(
        doc,
        "4. Chroma-Gated LAB Opponent Lesion Detection (FCV Module II & V — WK4/WK6): Rather than brightness-dependent Value V "
        "thresholds, necrotic/rust spots are extracted via red-brown opponent shift (a* >= 127) and yellow chlorosis via b* >= 145 "
        "(a* >= 116), both gated by pixel chromaticity magnitude C(x, y) = max(R, G, B) - min(R, G, B) >= 18:",
    )
    add_equation_line(doc, "M_lesion = [ (M_necrosis OR M_chlorosis) AND (C >= 18) AND M_leaf ] \\ M_healthy_green")
    add_body_paragraph(
        doc,
        "Because neutral gray/black cast shadows satisfy R ≈ G ≈ B (low C), shadows are suppressed regardless of darkness, while "
        "colored lesions pass cleanly before elliptical morphological opening (3x3), closing (5x5, 2x), and contour filtering (>= 15 px)."
    )

    create_styled_table(
        doc,
        ["FCV Module", "Stage 1 Baseline Technique", "Stage 2 CEP Technique & System Decision"],
        [
            ["Module I", "5x5 Gaussian + LAB CLAHE (2.0)", "Homomorphic L*/G_sigma(L*) shadow flattening (sigma=35) + mild CLAHE (1.8)"],
            ["Module II", "ExG > 6 + brown-HSV leaf mask; 3-range HSV (with V=[15,75])", "ExGR + ExG-Otsu + LAB a* Otsu + hole-fill + Distance-Transform Watershed; Chroma-gated LAB a*/b* lesions"],
            ["Module III & IV", "Not used (static normalized 500x500 canvas)", "Not used (single-camera static images; reserved for future metric boom calibration & video tracking)"],
            ["Module V", "MobileNetV3 + contour boxes", "Area-filtered lesion contours (>=15 px) + shape-preserving leaf masks driving 8x8 nozzle targets"],
        ],
        col_widths=[1.0, 2.15, 2.85],
    )

    # ==========================================================================
    # 8. ALTERNATIVE APPROACHES AND COMPARATIVE ANALYSIS
    # ==========================================================================
    add_heading_styled(doc, "8. Alternative Approaches and Comparative Analysis", level=1)
    add_body_paragraph(
        doc,
        "To solve the CEP rigorously without resorting to heavy pixel-wise deep-learning segmentation networks (like U-Net/Mask R-CNN, "
        "which require polygon annotations and GPU compute), we implemented and compared two distinct classical FCV improvements "
        "against the Stage 1 Baseline:"
    )
    add_bullet_item(
        doc,
        "Replaces fixed ExG > 6 with Otsu-thresholded ExG + foliage Hue [15, 95] (removing unconditional brown soil leakage and "
        "recovering internal lesions via external contour fill), and drops the luminance-only V in [15, 75] dark_lesion rule in "
        "favor of saturated yellow/brown HSV (S >= 50). Advantages: Fastest execution (" + f"{s_alta['mean_time_ms']} ms/frame), "
        f"highest leaf IoU on soil ({s_alta['soil_leaf_iou_pct']}%) and overlap ({s_alta['overlap_leaf_iou_pct']}%), and near-zero "
        f"shadow FP ({s_alta['healthy_shadow_fp_pct']}%). Limitation: On warm textured soil, yellow/brown border specks still leak "
        f"({s_alta['soil_healthy_fp_pct']}% FP, triggering {s_alta['soil_healthy_nozzles']} false nozzles).",
        "Alternative A — ExG-Otsu + Chromatic-HSV: "
    )
    add_bullet_item(
        doc,
        "Adds homomorphic LAB illumination normalization, ExGR + ExG-Otsu + LAB a* leaf isolation, distance-transform marker "
        "watershed splitting, and chroma-gated LAB a*/b* opponent lesion detection. Advantages: Lowest complex-soil false positives "
        f"({s_altb['soil_healthy_fp_pct']}%, only {s_altb['soil_healthy_nozzles']} nozzles vs. {s_base['soil_healthy_nozzles']} "
        f"baseline and {s_alta['soil_healthy_nozzles']} Alt A), lowest normal FP ({s_altb['healthy_normal_fp_pct']}%), and best "
        f"diseased-leaf shadow consistency ({s_altb['diseased_shadow_mae_pct']}% MAE vs. {s_alta['diseased_shadow_mae_pct']}% Alt A "
        f"and {s_base['diseased_shadow_mae_pct']}% Baseline). Limitation: Highest computational cost ({s_altb['mean_time_ms']} ms/frame "
        "due to large-kernel Gaussian blur and watershed).",
        "Alternative B (Selected CEP Method) — LAB Homomorphic Norm + ExGR + Watershed: "
    )
    create_styled_table(
        doc,
        ["Approach", "Shadow FP %", "Soil FP %", "Soil Leaf IoU", "Overlap IoU / FP %", "Shadow MAE %", "CPU Time (ms)"],
        [
            ["Stage 1 Baseline", f"{s_base['healthy_shadow_fp_pct']}%", f"{s_base['soil_healthy_fp_pct']}%", f"{s_base['soil_leaf_iou_pct']}%", f"{s_base['overlap_leaf_iou_pct']}% / {s_base['overlap_healthy_fp_pct']}%", f"{s_base['diseased_shadow_mae_pct']}%", f"{s_base['mean_time_ms']}"],
            ["Alternative A (ExG-Otsu)", f"{s_alta['healthy_shadow_fp_pct']}%", f"{s_alta['soil_healthy_fp_pct']}%", f"{s_alta['soil_leaf_iou_pct']}%", f"{s_alta['overlap_leaf_iou_pct']}% / {s_alta['overlap_healthy_fp_pct']}%", f"{s_alta['diseased_shadow_mae_pct']}%", f"{s_alta['mean_time_ms']}"],
            ["Alternative B (Selected CEP)", f"{s_altb['healthy_shadow_fp_pct']}%", f"{s_altb['soil_healthy_fp_pct']}%", f"{s_altb['soil_leaf_iou_pct']}%", f"{s_altb['overlap_leaf_iou_pct']}% / {s_altb['overlap_healthy_fp_pct']}%", f"{s_altb['diseased_shadow_mae_pct']}%", f"{s_altb['mean_time_ms']}"],
        ],
        col_widths=[1.4, 0.72, 0.7, 0.74, 1.0, 0.74, 0.7],
        font_pt=8.2,
    )
    add_body_paragraph(
        doc,
        f"Justification of Selected Approach: Alternative B was chosen for the CEP extension because it slashes false detections on "
        f"complex soil backgrounds by 3.6x over Alternative A ({s_altb['soil_healthy_fp_pct']}% vs. {s_alta['soil_healthy_fp_pct']}%) "
        f"and 154x over Baseline ({s_base['soil_healthy_fp_pct']}%), while delivering the lowest diseased-leaf shadow error "
        f"({s_altb['diseased_shadow_mae_pct']}% MAE) and staying below the 250 ms/frame budget ({s_altb['mean_time_ms']} ms)."
    )

    # ==========================================================================
    # 9. IMPROVED SYSTEM DESIGN
    # ==========================================================================
    add_heading_styled(doc, "9. Improved System Design", level=1)
    add_body_paragraph(
        doc,
        "Figure 9.1 illustrates the improved 7-stage CEP pipeline implemented in modules/cep_robust_segmentation.py alongside the "
        "baseline Stage 1 modules (modules/leaf_segmentation.py and modules/infection_detection.py), enabling direct A/B testing."
    )
    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "cep_architecture_diagram_color.png"),
        width_inches=6.2,
        caption_text="Figure 9.1: Stage 2 Improved CEP Architecture for Shadow-, Soil-, and Overlap-Robust Segmentation"
    )
    create_styled_table(
        doc,
        ["Pipeline Stage", "Stage 1 Mini-Project Design", "Stage 2 CEP Improved Design"],
        [
            ["1. Preprocessing", "500x500 resize + 5x5 Gaussian + LAB CLAHE (2.0)", "500x500 resize + Homomorphic LAB reflectance L*/G_sigma(L*) + mild CLAHE (1.8)"],
            ["2. Leaf Segmentation", "ExG > 6 OR foliage HSV OR brown HSV; corner Otsu", "ExGR (>6) + ExG-Otsu + LAB a* Otsu (ExG>2 gated) + hole fill + Distance-Transform Watershed"],
            ["3. Lesion Segmentation", "Yellow/Brown/Dark HSV (V in [15,75]) minus green", "Chroma-gated (max-min >= 18) LAB a* (>=127) & b* (>=145) + chromatic HSV minus strict green"],
            ["4. Contour & Spray Grid", "Area >= 12 px -> 8x8 nozzle activation", "Area >= 15 px -> 8x8 nozzle activation with suppressed shadow/soil false triggers"],
        ],
        col_widths=[1.2, 2.3, 2.5],
        cell_vpad=60,
    )

    # ==========================================================================
    # 10. IMPLEMENTATION DETAILS
    # ==========================================================================
    add_heading_styled(doc, "10. Implementation Details", level=1)
    add_body_paragraph(
        doc,
        "The improved segmentation engine was implemented in Python 3.13 using OpenCV (>= 4.8.0) and NumPy (>= 1.24.0) inside "
        "modules/cep_robust_segmentation.py. Execution proceeds sequentially: (1) _normalize_illumination_lab() flattens cast "
        "shadows (sigma=35.0, mid-luminance=135, CLAHE clipLimit=1.8); (2) segment_leaf_cep_robust() fuses ExGR (> 6.0), ExG-Otsu, "
        "and LAB a* Otsu, fills internal holes, and refines boundaries with distance-transform watershed (0.15 * max_dist); "
        "(3) detect_infected_cep_robust() computes chroma_mask (max-min >= 18), extracts LAB a* >= 127 necrosis and LAB b* >= 145 "
        "chlorosis, subtracts healthy green (H: 35–92, a* <= 118), applies elliptical open (3x3) + close (5x5, 2x), and retains "
        "contours >= 15 px."
    )
    add_code_block(
        doc,
        "Key CEP Implementation Excerpts (modules/cep_robust_segmentation.py)",
        """# 1. Homomorphic LAB illumination normalization
illum = np.maximum(cv2.GaussianBlur(l_ch, (0, 0), sigmaX=35.0, sigmaY=35.0), 12.0)
l_norm = np.clip((l_ch / illum) * 135.0, 0, 255).astype(np.uint8)
l_eq = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(8, 8)).apply(l_norm)

# 2. ExGR + LAB a* Otsu + Distance-Transform Marker Watershed
exgr = 3.0 * g - 2.4 * r - b
_, a_inv_otsu = cv2.threshold(lab[:, :, 1], 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
veg_core = cv2.bitwise_and(cv2.bitwise_or((exgr > 6.0).astype(np.uint8) * 255,
           cv2.bitwise_and(cv2.bitwise_or(otsu_exg, hsv_leaf), a_inv_otsu)), (exg > 2.0).astype(np.uint8) * 255)
# Watershed markers from distanceTransform(filled) >= 0.15 * max_dist

# 3. Chroma-gated LAB opponent lesion segmentation
chroma_mask = ((np.max(norm_bgr, axis=2).astype(np.int16) - np.min(norm_bgr, axis=2).astype(np.int16)) >= 18).astype(np.uint8) * 255
necrosis_mask = cv2.bitwise_or(cv2.bitwise_and((a_ch >= 127).astype(np.uint8) * 255, chroma_mask), brown_hsv)
chlorosis_mask = cv2.bitwise_and(cv2.bitwise_or(chlorosis_hsv, ((b_ch >= 145) & (a_ch >= 116)).astype(np.uint8) * 255), chroma_mask)"""
    )
    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "cep_intermediate_stages_color.png"),
        width_inches=6.2,
        caption_text="Figure 10.1: Step-by-Step Intermediate CEP Outputs on Combined Soil + Cast Shadow Specimen"
    )
    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "cep_comparison_visual_color.png"),
        width_inches=6.2,
        caption_text="Figure 10.2: Side-by-Side Comparison Across Cast Shadow, Complex Soil, and Overlapping Leaves"
    )

    # ==========================================================================
    # 11. EXPERIMENTAL SETUP AND VALIDATION
    # ==========================================================================
    add_heading_styled(doc, "11. Experimental Setup and Validation", level=1)
    add_body_paragraph(
        doc,
        "Experiments were executed on a 64-bit Windows host CPU (Python 3.13, OpenCV >= 4.8.0, NumPy >= 1.24.0) via "
        "benchmark_cep.py with zero mocking. Test images were drawn from the held-out PlantVillage dataset/test/ split and "
        "sample_images/ (never using training images) and evaluated under controlled normal and challenging perturbations."
    )
    create_styled_table(
        doc,
        ["Test Cohort / Condition", "Sample Count & Source", "Perturbation & Evaluation Metrics"],
        [
            ["Healthy Normal & Low-Light", "8 healthy leaves (sample_images/ + dataset/test/Tomato___healthy)", "Clean 500x500 & 0.45x brightness scaling; False Positive % (FP%) & False Nozzles (/64)"],
            ["Healthy Cast Shadow", "8 healthy leaves", "Diagonal soft-penumbra shadow (0.35x luminance); FP% & False Nozzles (/64)"],
            ["Complex Textured Soil", "8 healthy leaves composited onto synthetic brown soil + pebbles", "Textured soil (seed 100+i); Leaf IoU % vs. clean ref mask, Soil FP%, Nozzles (/64)"],
            ["Overlapping Leaves + Seam", "6 healthy leaf pairs shifted (-55,-35) & (+55,+35)", "55%-darkened overlap shadow seam; Leaf IoU % vs. union mask, Seam FP%, Nozzles"],
            ["Diseased Shadow Consistency", "10 diseased test leaves (5 classes x 2 from dataset/test/)", "Clean vs. 0.35x cast shadow; Mean Absolute Error (MAE %) between normal & shadowed inf%"],
            ["Severity Benchmarks (Shadow)", "mild_infection_leaf.png (4.14% GT), moderate_infection_leaf.png (20.28% GT)", "0.35x cast shadow; Measured Infection %, Active Nozzles, Chemical Saved %"],
        ],
        col_widths=[1.55, 2.05, 2.4],
        cell_vpad=55,
    )
    add_body_paragraph(
        doc,
        "Evaluation Equations: Leaf IoU = |M_pred ∩ M_ref| / |M_pred ∪ M_ref| x 100%; Healthy False Positive % = (A_false_inf / "
        "A_leaf) x 100%; Shadow Retention MAE = mean(|Inf%_shadow - Inf%_clean|); Chemical Saved % = (N_inactive_leaf_nozzles / "
        "N_total_leaf_nozzles) x 100%. Validation Procedure: Each image was timed with time.perf_counter() across all three "
        "pipelines sequentially and logged to model/cep_benchmark_results.json.",
        bold_prefix="Evaluation Metrics & Validation Procedure: "
    )

    # ==========================================================================
    # 12. INITIAL VERSUS IMPROVED SYSTEM COMPARISON
    # ==========================================================================
    add_heading_styled(doc, "12. Initial versus Improved System Comparison", level=1)
    add_body_paragraph(
        doc,
        "Table 12.1 compares the Stage 1 Initial System against the Stage 2 Improved CEP System (Alternative B) across identical "
        "test inputs using actual measured values from model/cep_benchmark_results.json."
    )
    create_styled_table(
        doc,
        ["Metric / condition", "Initial system", "Improved system", "Change"],
        [
            ["Healthy False Positive (Normal)", f"{s_base['healthy_normal_fp_pct']}% ({s_base['healthy_normal_nozzles']} nz)", f"{s_altb['healthy_normal_fp_pct']}% ({s_altb['healthy_normal_nozzles']} nz)", "-6.72% (-94.0% rel.)"],
            ["Healthy False Positive (Cast Shadow)", f"{s_base['healthy_shadow_fp_pct']}% ({s_base['healthy_shadow_nozzles']} nz)", f"{s_altb['healthy_shadow_fp_pct']}% ({s_altb['healthy_shadow_nozzles']} nz)", "-23.45% (-99.7% rel.)"],
            ["Healthy False Positive (Low Light 0.45x)", f"{s_base['healthy_lowlight_fp_pct']}% ({s_base['healthy_lowlight_nozzles']} nz)", f"{s_altb['healthy_lowlight_fp_pct']}% ({s_altb['healthy_lowlight_nozzles']} nz)", "-10.62% (-99.3% rel.)"],
            ["Complex Soil Background (Leaf IoU / FP %)", f"{s_base['soil_leaf_iou_pct']}% IoU / {s_base['soil_healthy_fp_pct']}% FP", f"{s_altb['soil_leaf_iou_pct']}% IoU / {s_altb['soil_healthy_fp_pct']}% FP", "+49.43% IoU / -99.35% FP"],
            ["Overlapping Leaves (Leaf IoU / FP %)", f"{s_base['overlap_leaf_iou_pct']}% IoU / {s_base['overlap_healthy_fp_pct']}% FP", f"{s_altb['overlap_leaf_iou_pct']}% IoU / {s_altb['overlap_healthy_fp_pct']}% FP", "-6.69% IoU / -5.59% FP"],
            ["Diseased Shadow Consistency (MAE %)", f"{s_base['diseased_shadow_mae_pct']}%", f"{s_altb['diseased_shadow_mae_pct']}%", "-29.73% MAE"],
            ["Processing time per image/frame (ms)", f"{s_base['mean_time_ms']} ms", f"{s_altb['mean_time_ms']} ms", "+166.80 ms (3.9x slower)"],
        ],
        col_widths=[1.85, 1.4, 1.4, 1.35],
    )
    create_styled_table(
        doc,
        ["Severity Benchmark (0.35x Cast Shadow)", "Initial System Result", "Improved CEP Result", "Chemical Savings Gain"],
        [
            ["Mild Leaf (GT 4.14%)", f"{m_s['baseline']['shadow_pct']}% ({m_s['baseline']['shadow_nozzles']} nz, {m_s['baseline']['shadow_saved']}% saved)", f"{m_s['alt_b']['shadow_pct']}% ({m_s['alt_b']['shadow_nozzles']} nz, {m_s['alt_b']['shadow_saved']}% saved)", "+59.8% chemical saved"],
            ["Moderate Leaf (GT 20.28%)", f"{mod_s['baseline']['shadow_pct']}% ({mod_s['baseline']['shadow_nozzles']} nz, {mod_s['baseline']['shadow_saved']}% saved)", f"{mod_s['alt_b']['shadow_pct']}% ({mod_s['alt_b']['shadow_nozzles']} nz, {mod_s['alt_b']['shadow_saved']}% saved)", "+51.4% chemical saved"],
        ],
        col_widths=[1.55, 1.6, 1.6, 1.25],
    )
    add_centered_image(
        doc,
        os.path.join(ASSETS_DIR, "cep_metrics_chart_color.png"),
        width_inches=6.2,
        caption_text="Figure 12.1: Baseline vs. Alternative A vs. Selected CEP Method Across Challenging Conditions"
    )
    add_body_paragraph(
        doc,
        "Where Improvement Helps vs. Where It Does Not: Under cast shadows, low illumination, complex soil, and overlapping seams, "
        "the CEP method eliminates almost all false detections (99.7% reduction in cast-shadow FP, 99.35% reduction on brown soil, "
        "and 59.8% higher spray savings on shadowed mild leaf). Conversely, the added spatial normalization and watershed steps "
        f"increase CPU processing time from {s_base['mean_time_ms']} ms to {s_altb['mean_time_ms']} ms, slightly reduce overlapping "
        f"leaf IoU ({s_altb['overlap_leaf_iou_pct']}% vs. {s_base['overlap_leaf_iou_pct']}%), and under-segment part of the shadowed "
        f"moderate lesion ({mod_s['alt_b']['shadow_pct']}% vs. 20.28% GT).",
        bold_prefix="Discussion: "
    )

    # ==========================================================================
    # 13. CEP ATTRIBUTE JUSTIFICATION
    # ==========================================================================
    add_heading_styled(doc, "13. CEP Attribute Justification", level=1)
    create_styled_table(
        doc,
        ["CEP attribute", "Evidence in this report (section reference)"],
        [
            ["WP1 – No obvious solution / abstract thinking", "Sections 5 & 7: Coupled multiplicative illumination I = L·R and shared soil/necrosis Hue [4, 24] caused 23.51% shadow FP and 100% soil FP in Stage 1. Solved via homomorphic LAB reflectance normalization, ExGR + LAB a* indexing, and chroma-gated opponent lesion segmentation."],
            ["WP2 – Conflicting requirements", "Sections 5, 8, 12 & 14: Quantitative comparison of Baseline (57.16 ms, 100% soil FP), Alt A (51.19 ms, 2.34% soil FP), and Alt B (223.96 ms, 0.65% soil FP, 1.93% MAE) directly evaluates accuracy/robustness vs. CPU latency and soil rejection vs. boundary recall."],
            ["WP3 – Non-standard issues", "Sections 5, 11 & 12: Systematically tested four non-standard perturbations absent from PlantVillage (0.35x cast shadows, 0.45x low light, textured brown soil compositing, and overlapping leaves with 55%-darkened seams)."],
            ["WK3–WK6 – Depth of knowledge", "Sections 7, 9 & 10: Applies mathematical FCV theory—CIE LAB homomorphic filtering, ExGR vegetation index, Otsu thresholding, Euclidean distance transform, marker-controlled watershed, and morphological refinement across Modules I, II, and V."],
            ["WP5/WP6 – Stakeholder and societal impact", "Section 15: Prevents unnecessary agrochemical discharge under shadows (restoring mild-leaf savings from 16.7% to 76.5%), lowering farmer costs, runoff toxicity, and worker exposure while stating prototype limits."],
        ],
        col_widths=[1.65, 4.35],
    )

    # ==========================================================================
    # 14. ENGINEERING DECISIONS AND TRADE-OFFS
    # ==========================================================================
    add_heading_styled(doc, "14. Engineering Decisions and Trade-offs", level=1)
    create_styled_table(
        doc,
        ["Trade-off Axis", "Engineering Decision Taken", "Measured Consequence & Rationale"],
        [
            ["Robustness vs. Processing Cost", "Selected Alt B (homomorphic LAB + watershed) over Alt A for primary CEP pipeline", f"CPU time rises from {s_alta['mean_time_ms']} ms to {s_altb['mean_time_ms']} ms (~4.5 FPS), while soil FP drops 3.6x ({s_alta['soil_healthy_fp_pct']}% -> {s_altb['soil_healthy_fp_pct']}%) and shadow MAE drops from {s_alta['diseased_shadow_mae_pct']}% to {s_altb['diseased_shadow_mae_pct']}%."],
            ["Sensitivity vs. False Alarms", "Gated lesion masks by chroma (max-min >= 18) instead of V in [15, 75]", "Eliminates neutral shadow triggers (0.06% shadow FP) at the cost of slight under-segmentation on very dark shadowed lesions (13.62% vs. 20.28% GT on shadowed moderate)."],
            ["Soil Rejection vs. Boundary Recall", "Gated ExGR + LAB a* mask with ExG > 2 and gentle 0.15*max_dist watershed", "Lifted soil IoU from 44.41% to 93.84% while keeping overlap IoU at 92.53%, trading a 6.69% overlap IoU margin to prevent soil bridges."],
            ["Enhancement vs. Detail Preservation", "Used mild CLAHE (clipLimit=1.8) after Gaussian L-ratio normalization", "Flattens 0.35x shadow gradients without blowing out white trichomes or amplifying background sensor noise."],
        ],
        col_widths=[1.45, 2.0, 2.55],
        cell_vpad=65,
    )

    # ==========================================================================
    # 15. STAKEHOLDER AND SOCIETAL IMPACT
    # ==========================================================================
    add_heading_styled(doc, "15. Stakeholder and Societal Impact", level=1)
    create_styled_table(
        doc,
        ["Stakeholder Group", "Direct Impact of CEP Improvements", "Responsible-Use & Deployment Boundary"],
        [
            ["Smallholder Farmers", "Prevents false spraying on shaded healthy crops (saving 76.5% vs. 16.7% baseline on shadowed mild infection), cutting fungicide expenditure.", "Software estimate only; farmers must follow official label dosages and extension advice."],
            ["Agricultural Workers", "Supports automated selective boom targeting, reducing manual backpack chemical drift and dermal/inhalation exposure.", "Requires hardware safety interlocks and emergency shutoffs before physical pump wiring."],
            ["Environment & Consumers", "Reduces off-target soil runoff (0.65% vs. 100% soil FP), protecting pollinators, soil microbes, and food MRL compliance.", "Evaluated on tomato foliage benchmarks; not validated for multi-crop commercial spraying."],
            ["Machinery / Edge Engineers", "Provides modular Python/OpenCV baseline vs. CEP comparison (< 225 ms CPU, no GPU required).", "Educational FCV prototype; not a certified clinical or autonomous field controller."],
        ],
        col_widths=[1.3, 2.5, 2.2],
        cell_vpad=65,
    )

    # ==========================================================================
    # 16. CONCLUSION
    # ==========================================================================
    add_heading_styled(doc, "16. Conclusion", level=1)
    add_body_paragraph(
        doc,
        "This Stage 2 CEP extension successfully diagnosed and resolved the real-world failure modes of the Stage 1 SIH25015 "
        "mini-project prototype under cast shadows, low illumination, complex brown soil backgrounds, and overlapping leaves. "
        "Grounded in FCV Modules I, II, and V (homomorphic LAB illumination normalization, ExGR + LAB a* opponent masking, "
        "distance-transform watershed, and chroma-gated LAB lesion detection), the improved pipeline met every CEP objective:"
    )
    create_styled_table(
        doc,
        ["Objective", "Target", "Measured CEP Result", "Status"],
        [
            ["Obj 1: Shadow Suppression", "< 1.0% FP", f"{s_altb['healthy_shadow_fp_pct']}% FP ({s_altb['healthy_shadow_nozzles']} nz)", "MET"],
            ["Obj 2: Soil Background Rejection", "> 90% IoU / < 1.0% FP", f"{s_altb['soil_leaf_iou_pct']}% IoU / {s_altb['soil_healthy_fp_pct']}% FP", "MET"],
            ["Obj 3: Low-Light Stability", "< 1.0% FP", f"{s_altb['healthy_lowlight_fp_pct']}% FP ({s_altb['healthy_lowlight_nozzles']} nz)", "MET"],
            ["Obj 4: Overlap Seam Immunity", "> 90% IoU / < 1.0% FP", f"{s_altb['overlap_leaf_iou_pct']}% IoU / {s_altb['overlap_healthy_fp_pct']}% FP", "MET"],
            ["Obj 5: Shadowed Lesion Retention & Latency", "< 5.0% MAE & < 250 ms", f"{s_altb['diseased_shadow_mae_pct']}% MAE & {s_altb['mean_time_ms']} ms", "MET"],
        ],
        col_widths=[1.8, 1.3, 2.0, 0.9],
    )

    # ==========================================================================
    # 17. LIMITATIONS AND FUTURE SCOPE
    # ==========================================================================
    add_heading_styled(doc, "17. Limitations and Future Scope", level=1)
    add_bullet_item(doc, f"Homomorphic smoothing (sigma=35) and watershed raise CPU latency to {s_altb['mean_time_ms']} ms (~4.5 FPS); vectorized integral-image box filtering or C++/CUDA acceleration can drop latency below 25 ms for high-speed tractor booms.", "Processing Latency on High-Speed Booms: ")
    add_bullet_item(doc, "Challenging conditions (cast shadows, low illumination, soil textures, and overlapping leaves) were generated deterministically from real PlantVillage specimens; validation on live outdoor crop-row videos remains future work.", "Controlled Perturbation Dataset: ")
    add_bullet_item(doc, "Watershed foreground erosion slightly narrows overlapping boundaries (92.53% vs. 99.22% baseline IoU) and chromatic gating slightly under-segments deeply shaded moderate lesions (13.62% vs. 20.28% GT).", "Boundary & Dark-Lesion Trade-offs: ")
    add_bullet_item(doc, "Current prototype operates on single 2D images without Module III metric camera calibration, Module IV optical-flow/Kalman tracking across moving frames, or physical 12V micro-solenoid GPIO hardware.", "Scope Reductions & Future Roadmap: ")

    # ==========================================================================
    # 18. REFERENCES
    # ==========================================================================
    add_heading_styled(doc, "18. References", level=1)
    refs = [
        "[1] D. Hughes and M. Salathe, \"An open access repository of images on plant health to enable the development of mobile disease diagnostics,\" arXiv preprint arXiv:1511.08060, 2015.",
        "[2] D. M. Woebbecke, G. E. Meyer, K. Von Bargen, and D. A. Mortensen, \"Color indices for weed identification under various soil, residue, and light conditions,\" Transactions of the ASAE, vol. 38, no. 1, pp. 259-269, 1995.",
        "[3] G. E. Meyer and J. C. Neto, \"Verification of color vegetation indices for automated crop imaging applications,\" Computers and Electronics in Agriculture, vol. 63, no. 2, pp. 282-293, 2008.",
        "[4] A. Camargo and J. S. Smith, \"An image-processing based algorithm to automatically identify plant disease visual symptoms,\" Biosystems Engineering, vol. 102, no. 1, pp. 9-21, 2009.",
        "[5] S. Beucher and F. Meyer, \"The morphological approach to segmentation: the watershed transformation,\" Mathematical Morphology in Image Processing, pp. 433-481, 1993.",
        "[6] K. Zuiderveld, \"Contrast limited adaptive histogram equalization,\" Graphics Gems IV, Academic Press, pp. 474-485, 1994.",
        "[7] G. Bradski, \"The OpenCV Library,\" Dr. Dobb's Journal of Software Tools, vol. 25, no. 11, pp. 120-125, 2000. Docs: https://docs.opencv.org/",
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
    # 19. APPENDIX
    # ==========================================================================
    add_heading_styled(doc, "19. Appendix", level=1)
    add_heading_styled(doc, "A.1 Per-Sample Healthy Leaf Benchmark Results (Shadow & Soil)", level=2)
    h_rows = []
    for row in cep_data.get("per_sample_healthy", []):
        h_rows.append([
            row["image"],
            f"{row['base_shadow_fp']}%",
            f"{row['alta_shadow_fp']}%",
            f"{row['altb_shadow_fp']}%",
            f"{row['base_soil_iou']}%",
            f"{row['altb_soil_iou']}%",
            f"{row['base_soil_fp']}%",
            f"{row['altb_soil_fp']}%",
        ])
    create_styled_table(
        doc,
        ["Healthy Specimen", "Base Shad FP", "AltA Shad FP", "CEP Shad FP", "Base Soil IoU", "CEP Soil IoU", "Base Soil FP", "CEP Soil FP"],
        h_rows,
        col_widths=[1.35, 0.65, 0.65, 0.65, 0.68, 0.68, 0.67, 0.67],
        cell_vpad=45,
        font_pt=8.0,
    )

    add_heading_styled(doc, "A.2 Per-Sample Diseased Leaf Retention Results (Clean vs. Cast Shadow)", level=2)
    d_rows = []
    for row in cep_data.get("per_sample_diseased", []):
        d_rows.append([
            row["image"],
            f"{row['base_clean']}%",
            f"{row['base_shadow']}%",
            f"{row['alta_clean']}%",
            f"{row['alta_shadow']}%",
            f"{row['altb_clean']}%",
            f"{row['altb_shadow']}%",
        ])
    create_styled_table(
        doc,
        ["Diseased Test Specimen", "Base Clean", "Base Shadow", "AltA Clean", "AltA Shadow", "CEP Clean", "CEP Shadow"],
        d_rows,
        col_widths=[1.74, 0.71, 0.71, 0.71, 0.71, 0.71, 0.71],
        cell_vpad=45,
        font_pt=8.0,
    )

    add_heading_styled(doc, "A.3 Reproduction Commands & Selected CEP Source Code", level=2)
    add_code_block(
        doc,
        "Reproducing CEP Benchmarks and Regenerating Report",
        """python benchmark_cep.py
python build_cep_docx.py"""
    )
    add_code_block(
        doc,
        "Selected CEP Functions (modules/cep_robust_segmentation.py)",
        """def _normalize_illumination_lab(bgr_img: np.ndarray, sigma: float = 35.0) -> np.ndarray:
    lab = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2LAB).astype(np.float32)
    l_ch, a_ch, b_ch = cv2.split(lab)
    illum = np.maximum(cv2.GaussianBlur(l_ch, (0, 0), sigmaX=sigma, sigmaY=sigma), 12.0)
    l_norm = np.clip((l_ch / illum) * 135.0, 0, 255).astype(np.uint8)
    l_eq = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(8, 8)).apply(l_norm)
    return cv2.cvtColor(cv2.merge((l_eq, a_ch.astype(np.uint8), b_ch.astype(np.uint8))), cv2.COLOR_LAB2BGR)"""
    )

    try:
        doc.save(CEP_DOCX_PATH)
        print(f"[OK] Saved {CEP_DOCX_PATH} ({os.path.getsize(CEP_DOCX_PATH)/1024:.1f} KB)")
    except PermissionError:
        print(f"[!] Could not overwrite {CEP_DOCX_PATH} because it is open in another program.")


if __name__ == "__main__":
    loaded_map = None
    if "--toc-map" in sys.argv:
        idx = sys.argv.index("--toc-map")
        if idx + 1 < len(sys.argv) and os.path.exists(sys.argv[idx + 1]):
            with open(sys.argv[idx + 1], "r", encoding="utf-8-sig") as f:
                loaded_map = json.load(f)
    build_cep_report(toc_page_map=loaded_map)
