# -*- coding: utf-8 -*-
"""
Build 28-slide HUST-styled PowerPoint presentation for:
"Thiết kế bộ lọc số thông thấp FIR trên nền tảng STM32"

4 sections = 4 presenters, spacious layout optimized for online screen-sharing:
- Slide 1: Cover (real names, MSSV, instructor, class code)
- Slide 2: Table of Contents (4 sections)
- Slide 3: Task Allocation (ordered 01 -> 04 matching speaking order)
- Slides 4-9:   Section 01 — Lê Xuân Trường (20233684): Lý thuyết
- Slides 10-15: Section 02 — Hoàng Quốc Trung (20233678): Thiết kế, lựa chọn & triển khai
- Slides 16-20: Section 03 — Nguyễn Thái Hoàng Long (20233508): Phân tích kết quả & HIL
- Slides 21-28: Section 04 — Nguyễn Minh Quân (20233596): Monte Carlo, DWT, đối chiếu, hạn chế & kết luận

Clones the SlideMaster & Layouts from Doc/Ref/Slide/Slide_OTFS_6G.v1.pptx.
IMPORTANT: Per user requirement, ESP32-STM32 UART bridge wiring details
are intentionally EXCLUDED from the slides (included in the report only).
"""

import os
import shutil
import tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
from PIL import Image

# === PATHS ===
ROOT = r"E:\Project\Thông tin vô tuyến"
REF_PPTX = os.path.join(ROOT, "Doc", "Ref", "Slide", "Slide_OTFS_6G.v1.pptx")
OUT_PPTX = os.path.join(ROOT, "Doc", "Slide", "Slide_Bo_loc_FIR_STM32.pptx")
HINH_DIR = os.path.join(ROOT, "Doc", "Bao_cao", "hinh")

# === HUST PALETTE ===
NAVY      = RGBColor(0x00, 0x37, 0x6F)
RED       = RGBColor(0xC0, 0x00, 0x00)
BG_BLUE   = RGBColor(0xEA, 0xF0, 0xF7)
BG_BLUE2  = RGBColor(0xEA, 0xF1, 0xF8)
BG_RED    = RGBColor(0xFB, 0xEF, 0xEF)
DARK_TEXT = RGBColor(0x26, 0x26, 0x26)
GRAY_TEXT = RGBColor(0x59, 0x59, 0x59)
MUTED_TXT = RGBColor(0x9A, 0xA3, 0xAD)
MUTED_OVL = RGBColor(0xC9, 0xCF, 0xD6)
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
TEAL      = RGBColor(0x09, 0x6C, 0x66)
BORDER_LT = RGBColor(0xCB, 0xD5, 0xE1)

FONT = "Arial"

TOC_ITEMS = [
    ("01", "Đặt vấn đề và cơ sở lý thuyết bộ lọc số FIR"),
    ("02", "Thiết kế, lựa chọn bộ lọc và triển khai hệ thống"),
    ("03", "Kết quả mô phỏng và kiểm chứng thực nghiệm HIL"),
    ("04", "Đánh giá mở rộng, đo hiệu năng và kết luận"),
]

# Cover card order (kept per user's original listing)
COVER_MEMBERS = [
    ("Nguyễn Minh Quân", "20233596"),
    ("Nguyễn Thái Hoàng Long", "20233508"),
    ("Hoàng Quốc Trung", "20233678"),
    ("Lê Xuân Trường", "20233684"),
]

# Task allocation order matching speaking flow 01 -> 04
SPEAKER_ORDER = [
    ("Lê Xuân Trường", "20233684", "Phần 01 · Đặt vấn đề, lý thuyết bộ lọc thông thấp FIR, cửa sổ Hamming, pha tuyến tính & quy đổi ADC."),
    ("Hoàng Quốc Trung", "20233678", "Phần 02 · Quy trình HIL 2 pha, so sánh lựa chọn bộ lọc (7 thiết kế), firmware STM32F411 & giao thức khung nhị phân."),
    ("Nguyễn Thái Hoàng Long", "20233508", "Phần 03 · Phân tích kết quả mô phỏng MATLAB (đáp ứng tần số, FFT, SNR) và kiểm chứng HIL 8.000 mẫu trên STM32."),
    ("Nguyễn Minh Quân", "20233596", "Phần 04 · Đánh giá mở rộng Monte Carlo (300 sim / 15 HIL), đo hiệu năng DWT, đối chiếu tài liệu chuẩn, hạn chế & kết luận."),
]


# === HELPER FUNCTIONS ===
def delete_all_slides(prs):
    xml_slides = prs.slides._sldIdLst
    for sldId in list(xml_slides):
        rId = sldId.get(qn("r:id"))
        prs.part.drop_rel(rId)
        xml_slides.remove(sldId)


def set_slide_number(slide, num):
    for ph in slide.placeholders:
        if ph.placeholder_format.type == 13:  # SLIDE_NUMBER
            tf = ph.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = str(num)
            r.font.name = FONT
            r.font.size = Pt(12)
            r.font.bold = True
            r.font.color.rgb = NAVY
            return


def set_title(slide, text, size=24, color=WHITE):
    for ph in slide.placeholders:
        if ph.placeholder_format.type == 1:  # TITLE
            tf = ph.text_frame
            tf.clear()
            tf.word_wrap = True
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = text
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = True
            r.font.color.rgb = color
            return
    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.12), Inches(12.4), Inches(0.68))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = color


def add_rect(slide, x, y, w, h, fill=BG_BLUE, line_color=None, line_pt=0.75, rounded=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and sp.adjustments:
        sp.adjustments[0] = 0.06
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    if line_color is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line_color
        sp.line.width = Pt(line_pt)
    return sp


def add_oval(slide, x, y, d, fill=NAVY, text="", font_size=14, text_color=WHITE):
    sp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    sp.line.fill.background()
    if text:
        tf = sp.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = text_color
    return sp


def add_textbox(slide, x, y, w, h, text="", size=13, bold=False, italic=False,
                color=DARK_TEXT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
                line_spacing=1.20):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    if text:
        lines = text.split("\n")
        for idx, line in enumerate(lines):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = line_spacing
            r = p.add_run()
            r.text = line
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.italic = italic
            r.font.color.rgb = color
    return tb


def add_rich_bullets(slide, x, y, w, h, items, size=12.5, space_after=6, line_spacing=1.20,
                     bullet_char="• "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if bullet_char:
            rb = p.add_run()
            rb.text = bullet_char
            rb.font.name = FONT
            rb.font.size = Pt(size)
            rb.font.bold = True
            rb.font.color.rgb = RED if idx % 2 == 1 and len(item) == 2 else NAVY
        prefix, body = item[0], item[1]
        pcolor = item[2] if len(item) >= 3 else DARK_TEXT
        if prefix:
            rp = p.add_run()
            rp.text = prefix
            rp.font.name = FONT
            rp.font.size = Pt(size)
            rp.font.bold = True
            rp.font.color.rgb = pcolor
        if body:
            rt = p.add_run()
            rt.text = body
            rt.font.name = FONT
            rt.font.size = Pt(size)
            rt.font.color.rgb = DARK_TEXT
    return tb


def add_pic_fit(slide, path, x, y, max_w, max_h, center=True):
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    nw = iw * ratio
    nh = ih * ratio
    px = x + (max_w - nw) / 2 if center else x
    py = y + (max_h - nh) / 2 if center else y
    return slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(nw), Inches(nh))


def set_cell_border(cell, color="CBD5E1", width="6350"):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        el = tcPr.find(qn(tag))
        if el is not None:
            tcPr.remove(el)
        ln = parse_xml(
            f'<{tag} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{width}" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'</{tag}>'
        )
        tcPr.append(ln)


def add_styled_table(slide, x, y, w, h, col_widths, headers, rows, font_size=11,
                     header_fill=NAVY, highlight_row=None, col_aligns=None, row_heights=None):
    nrows = len(rows) + 1
    ncols = len(headers)
    shape = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    for c_idx, cw in enumerate(col_widths):
        tbl.columns[c_idx].width = Inches(cw)
    if row_heights:
        for r_idx, rh in enumerate(row_heights):
            tbl.rows[r_idx].height = Inches(rh)

    for c_idx, htxt in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_fill
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.06)
        cell.margin_right = Inches(0.06)
        cell.margin_top = Inches(0.03)
        cell.margin_bottom = Inches(0.03)
        set_cell_border(cell, "FFFFFF", "6350")
        hlines = htxt.split("\n")
        for li, hline in enumerate(hlines):
            p = cell.text_frame.paragraphs[0] if li == 0 else cell.text_frame.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = hline
            r.font.name = FONT
            r.font.size = Pt(font_size)
            r.font.bold = True
            r.font.color.rgb = WHITE

    for r_idx, rdata in enumerate(rows, start=1):
        is_hl = (highlight_row is not None and r_idx - 1 == highlight_row)
        bg = RGBColor(0xD8, 0xE6, 0xF5) if is_hl else (WHITE if r_idx % 2 == 1 else BG_BLUE)
        for c_idx, val in enumerate(rdata):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.025)
            cell.margin_bottom = Inches(0.025)
            set_cell_border(cell, "D3DCE6", "4762")
            p = cell.text_frame.paragraphs[0]
            p.alignment = col_aligns[c_idx] if col_aligns else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(font_size)
            r.font.bold = is_hl or (c_idx == 0 and is_hl)
            r.font.color.rgb = NAVY if is_hl else DARK_TEXT
    return shape


def add_arrow_right(slide, x, y, w=0.35, h=0.20, fill=NAVY):
    sp = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    sp.line.fill.background()
    return sp


def add_divider_slide(prs, layout_toc, slide_num, active_idx, presenter_line=""):
    """active_idx: 1..4."""
    slide = prs.slides.add_slide(layout_toc)
    set_slide_number(slide, slide_num)
    set_title(slide, f"PHẦN 0{active_idx}", size=26, color=DARK_TEXT)
    ys = [1.80, 2.95, 4.10, 5.25]
    for i, (code, label) in enumerate(TOC_ITEMS, start=1):
        y = ys[i - 1]
        is_active = (i == active_idx)
        if is_active:
            add_rect(slide, 4.92, y - 0.16, 7.95, 0.96, fill=BG_BLUE2, rounded=True)
        add_oval(slide, 5.10, y, 0.64, fill=RED if is_active else MUTED_OVL,
                 text=code, font_size=14.5, text_color=WHITE)
        add_textbox(slide, 5.95, y + 0.04, 6.75, 0.56, label,
                    size=17.5 if is_active else 16,
                    bold=is_active,
                    color=NAVY if is_active else MUTED_TXT,
                    anchor=MSO_ANCHOR.MIDDLE)
    if presenter_line:
        add_textbox(slide, 5.95, ys[active_idx - 1] + 0.49, 6.60, 0.30, presenter_line,
                    size=11.5, italic=True, color=RED)
    return slide


def render_formula_png(latex, out_path, fontsize=16, color="#00376F", figsize=(4.2, 0.85)):
    fig = plt.figure(figsize=figsize, dpi=300)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.text(0.5, 0.5, latex, fontsize=fontsize, color=color,
            ha="center", va="center", transform=ax.transAxes)
    fig.savefig(out_path, transparent=True, dpi=300, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def main():
    os.makedirs(os.path.dirname(OUT_PPTX), exist_ok=True)
    tmp_dir = tempfile.mkdtemp(prefix="fir_slides_")
    try:
        # Crisp formula PNGs
        f_conv = os.path.join(tmp_dir, "f_conv.png")
        f_hamm = os.path.join(tmp_dir, "f_hamm.png")
        f_gd   = os.path.join(tmp_dir, "f_gd.png")
        f_adc  = os.path.join(tmp_dir, "f_adc.png")
        f_rmse = os.path.join(tmp_dir, "f_rmse.png")
        render_formula_png(r"$y[n] = \sum_{k=0}^{50} h[k]\,x[n-k]$", f_conv, fontsize=20, figsize=(4.6, 0.95))
        render_formula_png(r"$w[k] = 0{,}54 - 0{,}46\cos\!\left(\frac{2\pi k}{N}\right)$", f_hamm, fontsize=18, figsize=(4.8, 0.95))
        render_formula_png(r"$\tau_g = \frac{N}{2} = 25\;\mathrm{mẫu} = 3{,}125\;\mathrm{ms}$", f_gd, fontsize=17.5, figsize=(4.6, 0.85))
        render_formula_png(r"$x[n] = \dfrac{(c[n] \cdot 3{,}3 / 4095) - 1{,}65}{0{,}7779}$", f_adc, fontsize=17, figsize=(4.6, 0.95))
        render_formula_png(r"$\mathrm{RMSE}_{\mathrm{lt}} = \dfrac{\Delta}{\sqrt{12}} \approx 2{,}887 \times 10^{-5}$", f_rmse, fontsize=17, color="#C00000", figsize=(4.6, 0.95))

        prs = Presentation(REF_PPTX)
        layout_cover = prs.slide_layouts[0]
        layout_body  = prs.slide_layouts[1]
        layout_toc   = prs.slide_layouts[5]
        layout_end   = prs.slide_layouts[10]
        delete_all_slides(prs)

        # ==========================================================
        # SLIDE 1: COVER
        # ==========================================================
        s1 = prs.slides.add_slide(layout_cover)
        set_slide_number(s1, 1)
        add_textbox(s1, 0.45, 1.72, 9.10, 1.28,
                    "THIẾT KẾ BỘ LỌC SỐ THÔNG THẤP FIR\nTRÊN NỀN TẢNG STM32",
                    size=28, bold=True, color=RED, line_spacing=1.22)
        add_textbox(s1, 0.47, 3.16, 8.3, 0.46,
                    "Bài tập lớn học phần Thông tin vô tuyến",
                    size=19, bold=True, color=NAVY)
        add_textbox(s1, 0.47, 3.74, 8.2, 0.40,
                    "GVHD: GS.TS. Nguyễn Văn Đức        Mã lớp: 173878        Học kỳ: 20261",
                    size=13.5, bold=False, color=GRAY_TEXT)

        add_rect(s1, 0.47, 4.42, 6.20, 2.04, fill=BG_BLUE, rounded=True)
        add_textbox(s1, 0.72, 4.56, 5.6, 0.34, "Nhóm sinh viên thực hiện",
                    size=13.5, bold=True, color=RED)
        coords = [(0.72, 5.02), (3.65, 5.02), (0.72, 5.68), (3.65, 5.68)]
        for (mx, my), (mname, mmssv) in zip(coords, COVER_MEMBERS):
            tb = add_textbox(s1, mx, my, 2.85, 0.56, f"{mname}\nMSSV: {mmssv}",
                             size=12, bold=True, color=NAVY, line_spacing=1.22)
            p2 = tb.text_frame.paragraphs[1]
            for r in p2.runs:
                r.font.bold = False
                r.font.size = Pt(10.8)
                r.font.color.rgb = GRAY_TEXT

        # ==========================================================
        # SLIDE 2: TABLE OF CONTENTS (4 SECTIONS)
        # ==========================================================
        s2 = prs.slides.add_slide(layout_toc)
        set_slide_number(s2, 2)
        set_title(s2, "NỘI DUNG TRÌNH BÀY", size=25, color=DARK_TEXT)
        ys = [1.80, 2.95, 4.10, 5.25]
        for i, (code, label) in enumerate(TOC_ITEMS):
            y = ys[i]
            add_oval(s2, 5.10, y, 0.64, fill=NAVY if i % 2 == 0 else RED, text=code, font_size=14.5)
            add_textbox(s2, 5.95, y + 0.04, 6.75, 0.56, label,
                        size=17.5, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)

        # ==========================================================
        # SLIDE 3: TASK ALLOCATION (MATCHING SPEAKING ORDER 01 -> 04)
        # ==========================================================
        s3 = prs.slides.add_slide(layout_body)
        set_slide_number(s3, 3)
        set_title(s3, "PHÂN CÔNG CÔNG VIỆC", size=24)
        add_textbox(s3, 0.68, 1.06, 3.2, 0.36, "Thành viên", size=14, bold=True, color=RED)
        add_textbox(s3, 4.15, 1.06, 8.5, 0.36, "Nội dung trình bày & phụ trách chính", size=14, bold=True, color=RED)
        for i, (mname, mmssv, task) in enumerate(SPEAKER_ORDER):
            ry = 1.56 + i * 1.24
            add_rect(s3, 0.45, ry, 12.43, 1.08, fill=BG_BLUE, rounded=True)
            tb = add_textbox(s3, 0.68, ry, 3.30, 1.08, f"{mname}\nMSSV: {mmssv}",
                             size=14, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22)
            p2 = tb.text_frame.paragraphs[1]
            for r in p2.runs:
                r.font.bold = False
                r.font.size = Pt(11.5)
                r.font.color.rgb = GRAY_TEXT
            add_textbox(s3, 4.15, ry, 8.48, 1.08, task, size=12.6, color=DARK_TEXT,
                        anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.25)

        # ==========================================================
        # SECTION 01 — LÊ XUÂN TRƯỜNG (SLIDES 4–9): LÝ THUYẾT
        # ==========================================================
        add_divider_slide(prs, layout_toc, 4, 1, "Trình bày: Lê Xuân Trường (20233684)")

        # SLIDE 5: PROBLEM STATEMENT & OBJECTIVES
        s5 = prs.slides.add_slide(layout_body)
        set_slide_number(s5, 5)
        set_title(s5, "ĐẶT VẤN ĐỀ VÀ MỤC TIÊU ĐỀ TÀI", size=24)
        add_textbox(s5, 0.48, 1.08, 5.4, 0.34, "1. Bối cảnh thực tế", size=15.5, bold=True, color=NAVY)
        add_textbox(s5, 0.48, 1.42, 5.4, 0.90,
                    "Tín hiệu hữu ích tần số thấp (250 Hz, 600 Hz) trên đường truyền thường lẫn nhiễu giao thoa tần số cao (2.000 Hz) và nhiễu trắng ngẫu nhiên, làm méo mạnh dạng sóng thu.",
                    size=12.5, color=DARK_TEXT, line_spacing=1.22)
        add_textbox(s5, 0.48, 2.38, 5.4, 0.34, "2. Hạn chế của mạch lọc tương tự", size=15.5, bold=True, color=NAVY)
        add_rich_bullets(s5, 0.48, 2.74, 5.4, 1.25, [
            ("Sai số linh kiện: ", "Tụ/trở lệch 5–10% và trôi theo nhiệt độ."),
            ("Khó tái cấu hình: ", "Đổi tần số cắt phải thiết kế, hàn lại mạch."),
            ("Phi tuyến pha: ", "Dễ làm méo dạng sóng tín hiệu đa tần."),
        ], size=12.2, space_after=5)
        add_textbox(s5, 0.48, 4.08, 5.4, 0.34, "3. Yêu cầu đề tài trên STM32F411CEU6", size=15.5, bold=True, color=NAVY)
        add_textbox(s5, 0.48, 4.44, 5.4, 0.95,
                    "Theo yêu cầu đề tài thiết kế bộ lọc số trên STM32: nhóm thiết kế FIR 51 hệ số trên MATLAB, thực thi trên STM32F411CEU6 (Cortex-M4F, 96 MHz) và kiểm chứng HIL.",
                    size=12.5, color=DARK_TEXT, line_spacing=1.22)
        add_rect(s5, 0.48, 5.48, 5.40, 0.92, fill=BG_RED, rounded=True)
        add_textbox(s5, 0.64, 5.52, 5.08, 0.84,
                    "Mục tiêu: Giữ 250 Hz & 600 Hz, triệt nhiễu 2.000 Hz,\nRMSE giữa STM32 và MATLAB < 10⁻⁴, tải CPU thấp.",
                    size=12.2, bold=True, color=RED, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.25)

        add_pic_fit(s5, os.path.join(HINH_DIR, "01_tin_hieu.png"), 6.08, 1.04, 6.82, 4.86)
        add_textbox(s5, 6.10, 5.96, 6.78, 0.48,
                    "Tín hiệu sạch (trên), đầu vào ADC 12-bit có nhiễu 2 kHz + nhiễu trắng (giữa)\nvà đầu ra MATLAB sau lọc FIR đã bù trễ 25 mẫu (dưới).",
                    size=10.5, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER, line_spacing=1.18)

        # SLIDE 6: FIR DIRECT-FORM STRUCTURE & PHYSICAL INTUITION
        s6 = prs.slides.add_slide(layout_body)
        set_slide_number(s6, 6)
        set_title(s6, "CẤU TRÚC FIR DẠNG TRỰC TIẾP VÀ CƠ CHẾ LỌC VẬT LÝ", size=23)

        add_rect(s6, 0.50, 1.08, 12.33, 1.85, fill=BG_BLUE, line_color=BORDER_LT, line_pt=0.8, rounded=True)
        add_textbox(s6, 0.78, 1.20, 6.0, 0.32, "Sơ đồ cấu trúc FIR dạng trực tiếp (N = 50, M = 51 hệ số)",
                    size=12.5, bold=True, color=NAVY)
        labels = ["x[n]", "z⁻¹ → x[n−1]", "z⁻¹ → x[n−2]", "⋯", "z⁻¹ → x[n−50]", "Σ  →  y[n]"]
        colors = [WHITE, WHITE, WHITE, BG_BLUE, WHITE, NAVY]
        tcolors = [NAVY, DARK_TEXT, DARK_TEXT, NAVY, DARK_TEXT, WHITE]
        widths = [1.22, 1.52, 1.52, 0.65, 1.62, 1.62]
        cx = 1.35
        for i in range(6):
            bw = widths[i]
            if i == 3:
                add_textbox(s6, cx, 1.72, bw, 0.62, "⋯", size=22, bold=True, color=NAVY,
                            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            else:
                add_rect(s6, cx, 1.72, bw, 0.62, fill=colors[i],
                         line_color=NAVY if i != 5 else None, line_pt=1.3, rounded=True)
                add_textbox(s6, cx, 1.72, bw, 0.62, labels[i], size=12,
                            bold=(i in (0, 5)), color=tcolors[i],
                            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            if i < 5:
                add_arrow_right(s6, cx + bw + 0.08, 1.93, 0.24, 0.18, fill=RED if i == 4 else NAVY)
            cx += bw + 0.40
        add_textbox(s6, 0.85, 2.48, 11.6, 0.32,
                    "Không có nhánh hồi tiếp từ đầu ra y[n−k]  →  toàn bộ cực tại z = 0  →  ổn định tuyệt đối (BIBO).",
                    size=11.5, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_rect(s6, 0.50, 3.16, 12.33, 1.06, fill=WHITE, line_color=NAVY, line_pt=1.0, rounded=True)
        add_textbox(s6, 0.78, 3.24, 3.4, 0.32, "Phương trình sai phân FIR:", size=13, bold=True, color=RED, anchor=MSO_ANCHOR.MIDDLE)
        add_pic_fit(s6, f_conv, 3.80, 3.22, 5.20, 0.92)
        add_textbox(s6, 9.20, 3.28, 3.35, 0.82,
                    "N = 50 (bậc lọc)\nM = N + 1 = 51 hệ số (taps)\nKhông phụ thuộc y[n−k]",
                    size=11.5, color=GRAY_TEXT, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.25)

        add_rect(s6, 0.50, 4.46, 6.00, 1.90, fill=BG_BLUE, rounded=True)
        add_textbox(s6, 0.78, 4.62, 5.44, 0.36, "Sóng hữu ích 250 Hz (giữ nguyên)", size=15, bold=True, color=TEAL)
        add_textbox(s6, 0.78, 5.04, 5.44, 1.12,
                    "Tại fs = 8.000 Hz, một chu kỳ sóng 250 Hz dài tới 32 mẫu.\nTrong vùng trọng tâm quanh h[25], các mẫu gần như cùng chiều nên khi nhân trọng số dương rồi cộng dồn sẽ giữ nguyên biên độ.",
                    size=12.5, color=DARK_TEXT, line_spacing=1.28)

        add_rect(s6, 6.83, 4.46, 6.00, 1.90, fill=BG_RED, rounded=True)
        add_textbox(s6, 7.11, 4.62, 5.44, 0.36, "Nhiễu giao thoa 2.000 Hz (tự triệt tiêu)", size=15, bold=True, color=RED)
        add_textbox(s6, 7.11, 5.04, 5.44, 1.12,
                    "Một chu kỳ nhiễu 2.000 Hz chỉ dài 4 mẫu (2 mẫu dương, 2 mẫu âm liên tục).\nKhi cộng dồn có trọng số êm đều trên 51 mẫu, nửa dương và nửa âm tự triệt tiêu về gần 0.",
                    size=12.5, color=DARK_TEXT, line_spacing=1.28)

        # SLIDE 7: HAMMING WINDOW & LINEAR PHASE (+ 04_he_so_fir.png)
        s7 = prs.slides.add_slide(layout_body)
        set_slide_number(s7, 7)
        set_title(s7, "PHƯƠNG PHÁP CỬA SỔ HAMMING VÀ PHA TUYẾN TÍNH", size=23)

        add_rect(s7, 0.45, 1.08, 5.75, 1.48, fill=WHITE, line_color=BORDER_LT, line_pt=1.0, rounded=True)
        add_textbox(s7, 0.65, 1.16, 5.35, 0.32, "Hàm cửa sổ Hamming (M = 51 hệ số)", size=13, bold=True, color=RED, align=PP_ALIGN.CENTER)
        add_pic_fit(s7, f_hamm, 0.80, 1.50, 5.05, 0.90)

        add_rect(s7, 0.45, 2.72, 5.75, 1.38, fill=WHITE, line_color=BORDER_LT, line_pt=1.0, rounded=True)
        add_textbox(s7, 0.65, 2.80, 5.35, 0.32, "Độ trễ nhóm không đổi (pha tuyến tính)", size=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_pic_fit(s7, f_gd, 0.80, 3.16, 5.05, 0.80)

        add_rich_bullets(s7, 0.48, 4.28, 5.70, 2.15, [
            ("Tránh hiện tượng Gibbs: ", "Cắt thẳng hàm sinc (chữ nhật) tạo búp phụ cao; cửa sổ Hamming làm tắt êm hai đầu mảng hệ số."),
            ("Đối xứng gương h[k] = h[50−k]: ", "Mọi tần số hữu ích đều trễ đúng 25 mẫu (3,125 ms) → không méo pha giữa 250 Hz và 600 Hz."),
            ("Chuẩn hóa \"scale\" (fir1): ", "Tổng 51 hệ số Σh[k] = 1,0000 để giữ lợi 0 dB ở DC; fc đặt tại điểm suy hao −6 dB."),
        ], size=12, space_after=8, line_spacing=1.22)

        add_pic_fit(s7, os.path.join(HINH_DIR, "04_he_so_fir.png"), 6.42, 1.04, 6.46, 4.86)
        add_textbox(s7, 6.45, 5.96, 6.40, 0.46,
                    "Đáp ứng xung và 51 hệ số FIR Hamming đối xứng qua tâm k = 25\n(h[25] = 0,250199; hai đầu h[0] = h[50] = 0,000721).",
                    size=10.5, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER, line_spacing=1.2)

        # SLIDE 8: FIR VS IIR COMPARISON
        s8 = prs.slides.add_slide(layout_body)
        set_slide_number(s8, 8)
        set_title(s8, "SO SÁNH ĐẶC TÍNH GIỮA BỘ LỌC FIR VÀ IIR", size=24)

        add_styled_table(
            s8, 0.55, 1.24, 12.23, 4.15,
            col_widths=[2.65, 4.79, 4.79],
            headers=["Tiêu chí so sánh", "Bộ lọc FIR (đề tài sử dụng)", "Bộ lọc IIR (Butterworth, Chebyshev...)"],
            rows=[
                ["Cấu trúc tính toán", "Không hồi tiếp — chỉ dùng mẫu đầu vào x[n−k]", "Có hồi tiếp — dùng cả x[n−k] và y[n−k]"],
                ["Tính ổn định (BIBO)", "Luôn ổn định tuyệt đối bất kể sai số lượng tử", "Có thể mất ổn định nếu cực lệch ngoài vòng tròn đơn vị"],
                ["Đáp ứng pha", "Pha tuyến tính chính xác khi h[k] đối xứng", "Pha phi tuyến, độ trễ nhóm đổi theo tần số"],
                ["Chi phí tính (MAC)", "Nhiều hệ số hơn (51 MAC/mẫu cho bậc 50)", "Ít hệ số hơn cho cùng độ dốc vùng chuyển tiếp"],
                ["Ứng dụng phù hợp", "Bảo toàn dạng sóng đa tần, đo lường, DSP số", "Ứng dụng cần trễ thấp, ít quan tâm méo pha"],
            ],
            font_size=13,
            col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT],
        )

        add_rect(s8, 0.55, 5.62, 12.23, 0.78, fill=BG_BLUE, rounded=True)
        add_textbox(s8, 0.85, 5.66, 11.63, 0.70,
                    "Lý do chọn họ FIR: Đáp ứng yêu cầu ổn định tuyệt đối trên float32 và pha tuyến tính để bảo toàn dạng sóng đa tần 250 Hz + 600 Hz.",
                    size=13.5, bold=True, color=NAVY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # SLIDE 9: ADC 12-BIT QUANTIZATION & ROUNDING FLOOR
        s9 = prs.slides.add_slide(layout_body)
        set_slide_number(s9, 9)
        set_title(s9, "LƯỢNG TỬ HÓA ADC 12-BIT VÀ SÀN SAI SỐ LÀM TRÒN", size=23)

        add_rect(s9, 0.50, 1.18, 5.95, 4.46, fill=BG_BLUE, rounded=True)
        add_textbox(s9, 0.80, 1.38, 5.35, 0.40, "1. Quy đổi ADC 12-bit (0 .. 4.095)", size=16.5, bold=True, color=NAVY)
        add_rich_bullets(s9, 0.80, 1.90, 5.35, 1.65, [
            ("Dải điện áp một cực: ", "0 .. 3,3 V tương ứng 4.096 mức mã nguyên."),
            ("Dịch mức giữa 1,65 V: ", "Tín hiệu gốc dao động bất đối xứng [−1,5430; +1,4580]."),
            ("Hệ số tỉ lệ: ", "Kv = 0,777942 V/đơn vị (vào miền 0,45–2,85 V, không clip)."),
        ], size=12.5, space_after=8)
        add_rect(s9, 0.80, 3.68, 5.35, 1.18, fill=WHITE, line_color=BORDER_LT, line_pt=1.0, rounded=True)
        add_pic_fit(s9, f_adc, 0.92, 3.76, 5.11, 1.02)
        add_textbox(s9, 0.80, 4.98, 5.35, 0.48,
                    "STM32 thực hiện phép khôi phục ngược x[n] bằng float32\ntrước khi đưa vào tích chập FIR 51 hệ số.",
                    size=11, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER, line_spacing=1.2)

        add_rect(s9, 6.88, 1.18, 5.95, 4.46, fill=BG_RED, rounded=True)
        add_textbox(s9, 7.18, 1.38, 5.35, 0.40, "2. Đóng gói ×10.000 & Sàn sai số lý thuyết", size=16.5, bold=True, color=RED)
        add_rich_bullets(s9, 7.18, 1.90, 5.35, 1.65, [
            ("Truyền int32 cố định 4 byte: ", "Nhân đầu ra với 10.000 rồi làm tròn ±0,5."),
            ("Bước lượng tử đầu ra: ", "Δ = 1 / 10.000 = 10⁻⁴ đơn vị tín hiệu."),
            ("Sai số cực đại lý thuyết: ", "|e|max,lt = Δ / 2 = 5,0 × 10⁻⁵."),
        ], size=12.5, space_after=8)
        add_rect(s9, 7.18, 3.68, 5.35, 1.18, fill=WHITE, line_color=BORDER_LT, line_pt=1.0, rounded=True)
        add_pic_fit(s9, f_rmse, 7.30, 3.76, 5.11, 1.02)
        add_textbox(s9, 7.18, 4.98, 5.35, 0.48,
                    "Với sai số làm tròn phân bố đều trên [−Δ/2; +Δ/2],\nđây là mốc chuẩn để kiểm chứng phần cứng STM32.",
                    size=11, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER, line_spacing=1.2)

        add_rect(s9, 0.50, 5.82, 12.33, 0.58, fill=WHITE, line_color=NAVY, line_pt=1.0, rounded=True)
        add_textbox(s9, 0.72, 5.86, 11.89, 0.50,
                    "Tiêu chí đạt kiểm chứng HIL: đủ 8.000/8.000 mẫu, 0 lỗi khung truyền và RMSE(STM32 vs MATLAB) < 10⁻⁴.",
                    size=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        # ==========================================================
        # SECTION 02 — HOÀNG QUỐC TRUNG (SLIDES 10–15):
        # THIẾT KẾ, LỰA CHỌN BỘ LỌC & TRIỂN KHAI HỆ THỐNG
        # ==========================================================
        add_divider_slide(prs, layout_toc, 10, 2, "Trình bày: Hoàng Quốc Trung (20233678)")

        # SLIDE 11: 2-PHASE HIL WORKFLOW & SPECS
        s11 = prs.slides.add_slide(layout_body)
        set_slide_number(s11, 11)
        set_title(s11, "QUY TRÌNH HỆ THỐNG VÀ THÔNG SỐ THIẾT KẾ", size=24)

        add_rect(s11, 0.45, 1.05, 12.43, 2.28, fill=BG_BLUE, line_color=BORDER_LT, line_pt=0.75, rounded=True)
        add_textbox(s11, 0.70, 1.13, 6.0, 0.28, "Kiến trúc kiểm thử vòng kín HIL (2 pha vận hành)", size=12, bold=True, color=NAVY)

        nodes = [
            (0.70, 1.62, 2.50, 1.12, WHITE, NAVY, "1. Thiết kế (MATLAB)\nThongtinvotuyen.m\nTạo 51 hệ số & 8.000 mã ADC"),
            (3.75, 1.62, 2.55, 1.12, WHITE, NAVY, "2. Điều phối (MATLAB)\nrun_stm32_fir_usb.m\nĐóng gói 125 khung 'FIR1'"),
            (6.85, 1.62, 2.50, 1.12, NAVY, None, "3. Phần cứng STM32\nSTM32F411CEU6 (96 MHz)\nFPU cứng tính FIR 51 taps"),
            (9.90, 1.62, 2.65, 1.12, WHITE, TEAL, "4. Đánh giá kết quả\nstm32_usb_results.csv\nĐồ thị & kiểm tra RMSE"),
        ]
        for idx, (nx, ny, nw, nh, nfill, nline, ntxt) in enumerate(nodes):
            add_rect(s11, nx, ny, nw, nh, fill=nfill, line_color=nline, line_pt=1.3, rounded=True)
            add_textbox(s11, nx + 0.08, ny + 0.06, nw - 0.16, nh - 0.12, ntxt,
                        size=11.5, bold=(idx == 2), color=WHITE if idx == 2 else DARK_TEXT,
                        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22)
        add_arrow_right(s11, 3.28, 2.08, 0.39, 0.20, NAVY)
        add_textbox(s11, 3.20, 1.80, 0.55, 0.24, ".mat", size=9.5, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_arrow_right(s11, 6.38, 1.98, 0.39, 0.16, NAVY)
        sp_back = s11.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(6.38), Inches(2.24), Inches(0.39), Inches(0.16))
        sp_back.fill.solid(); sp_back.fill.fore_color.rgb = RED; sp_back.line.fill.background()
        add_textbox(s11, 6.26, 2.45, 0.65, 0.24, "COM", size=9.5, bold=True, color=RED, align=PP_ALIGN.CENTER)
        add_arrow_right(s11, 9.43, 2.08, 0.39, 0.20, TEAL)
        add_textbox(s11, 0.75, 2.86, 11.8, 0.34,
                    "Pha Offline (1 lần khi đổi bộ lọc): xuất fir_coefficients.h → biên dịch & nạp Flash STM32   |   Pha Runtime (HIL): trao đổi 'FIR1' / 'OUT1' qua cổng nối tiếp (COM).",
                    size=10.8, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        spec_cards = [
            (0.45, "Thông số bộ lọc FIR", [
                ("Lấy mẫu fs: ", "8.000 Hz (Ts = 125 µs)"),
                ("Tần số cắt fc: ", "1.000 Hz (−6 dB)"),
                ("Cấu trúc: ", "Bậc 50 (51 hệ số), Hamming"),
                ("Trễ nhóm: ", "25 mẫu = 3,125 ms"),
                ("Chuẩn hóa: ", "\"scale\" → Σh[k] = 1"),
            ]),
            (4.70, "Tín hiệu thử nghiệm", [
                ("Hữu ích: ", "0,65·sin(250 Hz) + 0,30·sin(600 Hz)"),
                ("Giao thoa: ", "0,40·sin(2.000 Hz + π/7)"),
                ("Nhiễu trắng: ", "0,10·randn (rng seed 7)"),
                ("Độ dài: ", "1,0 s = 8.000 mẫu (Δf = 1 Hz)"),
                ("ADC giả lập: ", "12-bit, 0..3,3 V (không clip)"),
            ]),
            (8.95, "Nền tảng thực thi HIL", [
                ("MCU: ", "STM32F411CEU6 (Cortex-M4F)"),
                ("Xung nhịp: ", "96 MHz (FPU fpv4-sp-d16)"),
                ("Trình biên dịch: ", "ARM GCC 14.3, hard-float"),
                ("Kích thước bin: ", "5.548 byte Flash"),
                ("Tiêu chí đạt: ", "8.000 mẫu, RMSE < 10⁻⁴"),
            ]),
        ]
        for sx, stitle, sbullets in spec_cards:
            add_rect(s11, sx, 3.60, 3.93, 2.75, fill=WHITE, line_color=BORDER_LT, line_pt=1.0, rounded=True)
            add_rect(s11, sx, 3.60, 3.93, 0.46, fill=NAVY, rounded=False)
            add_textbox(s11, sx + 0.12, 3.62, 3.69, 0.42, stitle, size=13, bold=True, color=WHITE,
                        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            add_rich_bullets(s11, sx + 0.14, 4.18, 3.65, 2.08, sbullets, size=11.5, space_after=6)

        # SLIDE 12: COMPARE 4 WINDOWS
        s12 = prs.slides.add_slide(layout_body)
        set_slide_number(s12, 12)
        set_title(s12, "LỰA CHỌN BỘ LỌC (1/3): SO SÁNH 4 HÀM CỬA SỔ", size=23)

        add_pic_fit(s12, os.path.join(HINH_DIR, "compare_windows.png"), 0.42, 1.06, 7.15, 5.10)
        add_textbox(s12, 0.45, 6.18, 7.10, 0.28,
                    "Đáp ứng biên độ dB của 4 cửa sổ ở cùng bậc N = 50 (đo đồng bộ từ mẫu 102).",
                    size=10.2, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_styled_table(
            s12, 7.75, 1.12, 5.13, 2.55,
            col_widths=[1.43, 0.92, 0.95, 0.93, 0.90],
            headers=["Cửa sổ", "Gợn (dB)", "StopMin*", "Tone 2k", "SNRout"],
            rows=[
                ["Rect50",     "0,883", "23,32", "37,48", "20,31"],
                ["Hann50",     "0,420", "27,71", "75,29", "20,55"],
                ["Hamming50",  "0,314", "29,76", "60,95", "20,53"],
                ["Blackman50", "0,796", "21,17", "85,63", "20,62"],
            ],
            font_size=10.8,
            highlight_row=2,
        )

        add_rect(s12, 7.75, 3.88, 5.13, 2.48, fill=BG_BLUE, rounded=True)
        add_textbox(s12, 8.00, 4.02, 4.65, 0.36, "Nhận xét lựa chọn cửa sổ", size=14.5, bold=True, color=RED)
        add_rich_bullets(s12, 8.00, 4.44, 4.65, 1.80, [
            ("Hamming50 cân bằng nhất: ", "Gợn nhỏ nhất (0,314 dB) và StopMin tốt nhất (29,76 dB từ 1.200 Hz)."),
            ("*Lưu ý Blackman50: ", "StopMin đo cố định từ 1.200 Hz nên thấp hơn Rect50 (dải chuyển tiếp rộng), dù tại 2 kHz đạt 85,63 dB."),
        ], size=11.5, space_after=8, line_spacing=1.24)

        # SLIDE 13: COMPARE 3 FIR ORDERS
        s13 = prs.slides.add_slide(layout_body)
        set_slide_number(s13, 13)
        set_title(s13, "LỰA CHỌN BỘ LỌC (2/3): ĐÁNH ĐỔI BẬC LỌC FIR", size=23)

        add_pic_fit(s13, os.path.join(HINH_DIR, "compare_orders.png"), 0.42, 1.06, 7.15, 5.10)
        add_textbox(s13, 0.45, 6.18, 7.10, 0.28,
                    "Đáp ứng biên độ dB của cửa sổ Hamming tại bậc 20, 50 và 100.",
                    size=10.2, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_styled_table(
            s13, 7.75, 1.12, 5.13, 2.25,
            col_widths=[1.48, 0.85, 0.96, 0.90, 0.94],
            headers=["Thiết kế", "MAC", "Gợn (dB)", "StopMin", "Trễ (ms)"],
            rows=[
                ["Hamming20",  "21",  "2,468", "12,28", "1,250"],
                ["Hamming50",  "51",  "0,314", "29,76", "3,125"],
                ["Hamming100", "101", "0,020", "56,18", "6,250"],
            ],
            font_size=11,
            highlight_row=1,
        )

        add_rect(s13, 7.75, 3.60, 5.13, 2.76, fill=BG_BLUE, rounded=True)
        add_textbox(s13, 8.00, 3.74, 4.65, 0.36, "Cân bằng hiệu năng & chi phí", size=14.5, bold=True, color=RED)
        add_rich_bullets(s13, 8.00, 4.16, 4.65, 2.08, [
            ("Bậc 20 (168k MAC/s): ", "Trễ thấp nhưng gợn lớn (2,47 dB) và StopMin yếu (12,28 dB)."),
            ("Bậc 100 (808k MAC/s): ", "Chắn tốt (56,18 dB) nhưng gấp đôi số phép tính & trễ (6,25 ms)."),
            ("Bậc 50 (408k MAC/s): ", "Điểm cân bằng hợp lý giữa chất lượng lọc, độ trễ và tài nguyên CPU."),
        ], size=11.5, space_after=8, line_spacing=1.24)

        # SLIDE 14: FIR HAMMING50 VS IIR BUTTER6 GROUP DELAY
        s14 = prs.slides.add_slide(layout_body)
        set_slide_number(s14, 14)
        set_title(s14, "LỰA CHỌN BỘ LỌC (3/3): FIR HAMMING50 VÀ IIR BUTTER6", size=22.5)

        add_pic_fit(s14, os.path.join(HINH_DIR, "compare_fir_vs_iir_groupdelay.png"), 0.45, 1.05, 7.65, 4.15)
        add_styled_table(
            s14, 0.45, 5.26, 7.65, 1.22,
            col_widths=[1.55, 1.22, 1.22, 1.22, 1.22, 1.22],
            headers=["Thiết kế", "Gợn (dB)", "StopMin", "Tone 2k", "Trễ @250Hz", "Trễ @600Hz"],
            rows=[
                ["Hamming50",     "0,314 dB", "29,76 dB", "60,95 dB", "25,00 mẫu", "25,00 mẫu"],
                ["Butter6 (IIR)", "0,229 dB", "11,15 dB", "45,93 dB", "4,81 mẫu",  "5,77 mẫu"],
            ],
            font_size=10.2,
            highlight_row=0,
        )

        add_rect(s14, 8.38, 1.12, 4.50, 5.36, fill=BG_BLUE, rounded=True)
        add_textbox(s14, 8.64, 1.32, 4.00, 0.38, "Nhận xét chuyên môn", size=16, bold=True, color=NAVY)
        add_rich_bullets(s14, 8.64, 1.82, 4.00, 3.25, [
            ("Hamming50 (đường xanh): ", "Trễ nhóm phẳng tại 25 mẫu (3,125 ms) trên toàn bộ 0–800 Hz → bảo toàn pha tương đối giữa 250 Hz và 600 Hz."),
            ("Butter6 (đường cam): ", "Trễ nhỏ hơn (0,601 ms @ 250 Hz; 0,722 ms @ 600 Hz) nhưng đổi theo tần số → gây méo dạng sóng đa tần."),
            ("Lưu ý quy ước fc: ", "fir1 đặt fc = 1.000 Hz tại −6 dB, còn butter đặt fc tại −3 dB."),
            ("Đo đồng bộ: ", "Cả 7 thiết kế đều đánh giá từ mẫu thứ 102."),
        ], size=11.4, space_after=8, line_spacing=1.22)
        add_rect(s14, 8.64, 5.34, 4.00, 0.88, fill=BG_RED, rounded=True)
        add_textbox(s14, 8.80, 5.40, 3.68, 0.76,
                    "Chốt thiết kế: FIR Hamming bậc 50\n(cân bằng gợn, dải chắn, pha tuyến tính và chi phí CPU).",
                    size=11.2, bold=True, color=RED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.2)

        # SLIDE 15: FIRMWARE ARCHITECTURE & BINARY PROTOCOL
        s15 = prs.slides.add_slide(layout_body)
        set_slide_number(s15, 15)
        set_title(s15, "TRIỂN KHAI FIRMWARE VÀ GIAO THỨC KHUNG NHỊ PHÂN", size=23)

        add_rect(s15, 0.45, 1.08, 6.05, 5.34, fill=BG_BLUE, rounded=True)
        add_textbox(s15, 0.72, 1.24, 5.5, 0.36, "Luồng xử lý bên trong main_uart.c (5.548 B Flash)", size=14.5, bold=True, color=NAVY)
        steps = [
            ("1", "Khôi phục điện áp & khử offset 1,65 V",
             "Đổi mã ADC 12-bit (0..4095) về miền tín hiệu gốc x[n] bằng float32 trên phần cứng."),
            ("2", "Bộ đệm vòng firHistory[51]",
             "Ghi mẫu mới theo chỉ số xoay vòng % 51, không tốn chi phí dịch chuyển 50 phần tử trong RAM."),
            ("3", "Tự xóa trạng thái tại sequence == 0",
             "Giữ liên tục lịch sử qua ranh giới 125 gói; chỉ reset về 0 khi bắt đầu lượt đo mới."),
            ("4", "Tích chập 51 taps trên FPU cứng",
             "Biên dịch ARM GCC 14.3 (-mfpu=fpv4-sp-d16 -mfloat-abi=hard), sinh trực tiếp lệnh vfma.f32."),
        ]
        for idx, (snum, st, sb) in enumerate(steps):
            sy = 1.80 + idx * 1.12
            add_oval(s15, 0.72, sy + 0.08, 0.48, fill=NAVY if idx % 2 == 0 else RED, text=snum, font_size=13)
            tb = add_textbox(s15, 1.34, sy - 0.02, 4.92, 0.90, f"{st}\n{sb}",
                             size=11.6, color=DARK_TEXT, line_spacing=1.22)
            p1 = tb.text_frame.paragraphs[0]
            for r in p1.runs:
                r.font.bold = True; r.font.color.rgb = NAVY

        add_rect(s15, 6.78, 1.08, 6.10, 3.30, fill=WHITE, line_color=BORDER_LT, line_pt=1.0, rounded=True)
        add_textbox(s15, 7.04, 1.22, 5.58, 0.34, "Cấu trúc khung hỏi–đáp nhị phân (count = 64 mẫu)", size=14, bold=True, color=RED)

        add_textbox(s15, 7.04, 1.66, 5.58, 0.28, "Chiều đi  PC → STM32  ('FIR1' — 135 byte):", size=11.5, bold=True, color=NAVY)
        fir_fields = [("FIR1\n4 B", 1.05, NAVY, WHITE), ("seq\n2 B", 0.85, BG_BLUE, NAVY),
                      ("cnt\n1 B", 0.75, BG_BLUE, NAVY), ("64 × adcCode (uint16 LE)\n128 B", 2.95, RGBColor(0xD8, 0xE6, 0xF5), DARK_TEXT)]
        fx = 7.04
        for txt, fw, ffill, fcol in fir_fields:
            add_rect(s15, fx, 1.98, fw - 0.04, 0.74, fill=ffill, line_color=NAVY, line_pt=0.9, rounded=False)
            add_textbox(s15, fx, 1.98, fw - 0.04, 0.74, txt, size=10.2, bold=(ffill == NAVY),
                        color=fcol, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.18)
            fx += fw

        add_textbox(s15, 7.04, 2.92, 5.58, 0.28, "Chiều về  STM32 → PC  ('OUT1' — 263 byte):", size=11.5, bold=True, color=RED)
        out_fields = [("OUT1\n4 B", 1.05, RED, WHITE), ("seq\n2 B", 0.85, BG_RED, RED),
                      ("cnt\n1 B", 0.75, BG_RED, RED), ("64 × y × 10.000 (int32 LE)\n256 B", 2.95, BG_RED, DARK_TEXT)]
        fx = 7.04
        for txt, fw, ffill, fcol in out_fields:
            add_rect(s15, fx, 3.24, fw - 0.04, 0.74, fill=ffill, line_color=RED, line_pt=0.9, rounded=False)
            add_textbox(s15, fx, 3.24, fw - 0.04, 0.74, txt, size=10.2, bold=(ffill == RED),
                        color=fcol, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.18)
            fx += fw

        add_rect(s15, 6.78, 4.58, 6.10, 1.84, fill=BG_BLUE, rounded=True)
        add_textbox(s15, 7.04, 4.70, 5.58, 0.34, "Hiệu năng trao đổi & thực thi nền (8.000 mẫu)", size=13.5, bold=True, color=NAVY)
        add_rich_bullets(s15, 7.04, 5.08, 5.58, 1.24, [
            ("Cơ chế khóa bước: ", "125 lượt hỏi–đáp nối tiếp, không tràn đệm dù không dùng DMA."),
            ("Lưu lượng 2 chiều: ", "125 × (135 + 263) = 49.750 byte (≈ 48,6 KB)."),
            ("Phân bổ thời gian (~6,04 s): ", "Truyền nối tiếp chiếm ~4,6 s; tính FIR trên chip chỉ ≈ 0,078 s (1,3%)."),
        ], size=11.2, space_after=5, line_spacing=1.18)

        # ==========================================================
        # SECTION 03 — NGUYỄN THÁI HOÀNG LONG (SLIDES 16–20):
        # PHÂN TÍCH KẾT QUẢ MÔ PHỎNG & KIỂM CHỨNG HIL
        # ==========================================================
        add_divider_slide(prs, layout_toc, 16, 3, "Trình bày: Nguyễn Thái Hoàng Long (20233508)")

        # SLIDE 17: MATLAB RESULTS (1/2) — FREQUENCY & PHASE RESPONSE
        s17 = prs.slides.add_slide(layout_body)
        set_slide_number(s17, 17)
        set_title(s17, "KẾT QUẢ MÔ PHỎNG MATLAB (1/2): ĐÁP ỨNG TẦN SỐ VÀ PHA", size=22.5)

        add_pic_fit(s17, os.path.join(HINH_DIR, "02_dap_ung_tan_so.png"), 0.42, 1.02, 8.20, 5.20)
        add_textbox(s17, 0.45, 6.24, 8.15, 0.28,
                    "Đáp ứng biên độ tuyến tính (trên), độ lợi dB (giữa) và pha tuyến tính trong dải thông (dưới).",
                    size=10.2, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_rect(s17, 8.86, 1.08, 4.02, 5.30, fill=BG_BLUE, rounded=True)
        k17 = [
            ("0,314 dB", "Gợn dải thông 0–800 Hz (p-p)", NAVY, 1.24),
            ("−6,01 dB", "Độ lợi tại fc = 1.000 Hz (chuẩn fir1)", RED, 2.28),
            ("≥ 29,76 dB", "Suy hao tối thiểu từ 1.200 Hz trở lên", TEAL, 3.32),
        ]
        for big, sub, col, ky in k17:
            add_textbox(s17, 9.08, ky, 3.58, 0.50, big, size=26, bold=True, color=col, align=PP_ALIGN.CENTER)
            add_textbox(s17, 9.08, ky + 0.48, 3.58, 0.40, sub, size=11, color=DARK_TEXT, align=PP_ALIGN.CENTER)
        add_rect(s17, 9.08, 4.50, 3.58, 1.66, fill=WHITE, line_color=BORDER_LT, line_pt=0.8, rounded=True)
        add_rich_bullets(s17, 9.22, 4.62, 3.30, 1.44, [
            ("250 Hz: ", "+0,0078 dB (giữ nguyên)."),
            ("600 Hz: ", "+0,0122 dB (giữ nguyên)."),
            ("Đường pha: ", "Thẳng trong dải thông → pha tuyến tính."),
        ], size=11, space_after=6)

        # SLIDE 18: MATLAB RESULTS (2/2) — FFT SPECTRUM & SNR
        s18 = prs.slides.add_slide(layout_body)
        set_slide_number(s18, 18)
        set_title(s18, "KẾT QUẢ MÔ PHỎNG MATLAB (2/2): PHỔ FFT VÀ CẢI THIỆN SNR", size=22.5)

        add_pic_fit(s18, os.path.join(HINH_DIR, "03_pho_fft.png"), 0.42, 1.02, 7.65, 5.18)
        add_textbox(s18, 0.45, 6.22, 7.60, 0.28,
                    "Phổ biên độ một phía (FFT 8.000 mẫu, Δf = 1 Hz): giữ 250 & 600 Hz, giảm mạnh tone 2.000 Hz.",
                    size=10.2, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_pic_fit(s18, os.path.join(HINH_DIR, "05_snr.png"), 8.28, 1.04, 4.60, 2.75)

        add_rect(s18, 8.28, 3.94, 4.60, 1.18, fill=BG_RED, rounded=True)
        add_textbox(s18, 8.48, 4.02, 4.20, 0.54, "−60,95 dB", size=26, bold=True, color=RED, align=PP_ALIGN.CENTER)
        add_textbox(s18, 8.48, 4.56, 4.20, 0.46, "Suy hao tại tone nhiễu 2.000 Hz\n(biên độ nhiễu chỉ còn ≈ 0,09%)", size=10.8, color=DARK_TEXT, align=PP_ALIGN.CENTER, line_spacing=1.18)

        add_rect(s18, 8.28, 5.26, 4.60, 1.18, fill=BG_BLUE, rounded=True)
        add_textbox(s18, 8.48, 5.34, 4.20, 0.54, "+16,01 dB", size=26, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_textbox(s18, 8.48, 5.88, 4.20, 0.46, "Cải thiện SNR: 4,54 → 20,54 dB (×39,9 công suất)\n(giảm nhiễu toàn bản ghi: 16,00 dB)", size=10.5, color=DARK_TEXT, align=PP_ALIGN.CENTER, line_spacing=1.18)

        # SLIDE 19: HIL VERIFICATION HERO RESULTS (8.000 SAMPLES)
        s19 = prs.slides.add_slide(layout_body)
        set_slide_number(s19, 19)
        set_title(s19, "KẾT QUẢ KIỂM CHỨNG HIL TRÊN STM32F411 (8.000 MẪU)", size=23)

        add_textbox(s19, 0.45, 0.96, 7.9, 0.30,
                    "fs = 8.000 Hz  |  125 gói × 64 mẫu  |  0 lỗi khung / thứ tự  |  Khóa bước hỏi–đáp",
                    size=11, bold=True, color=GRAY_TEXT)
        add_pic_fit(s19, os.path.join(HINH_DIR, "06_doi_chieu_MATLAB_STM32.png"), 0.45, 1.28, 7.92, 3.68)

        add_styled_table(
            s19, 0.45, 5.04, 7.92, 1.46,
            col_widths=[1.42, 1.15, 1.28, 1.38, 1.42, 1.27],
            headers=["Mẫu n", "adcCode", "x_adc[n]", "y_STM32", "y_MATLAB", "Sai số"],
            rows=[
                ["0 (seq 0)",   "2128", "+0,08339", "+0,0001", "+0,000060", "+3,99×10⁻⁵"],
                ["3 (âm)",      "2397", "+0,43146", "−0,0005", "−0,000464", "−3,61×10⁻⁵"],
                ["100 (seq 1)", "2617", "+0,58994", "+0,2834", "+0,283397", "+2,79×10⁻⁶"],
                ["496 (max)",   "2449", "+0,41591", "−0,3318", "−0,331750", "−5,01×10⁻⁵"],
            ],
            font_size=9.7,
            highlight_row=3,
        )

        add_rect(s19, 8.58, 1.02, 4.30, 5.48, fill=BG_BLUE, rounded=True)
        add_textbox(s19, 8.80, 1.16, 3.86, 0.60, "2,88×10⁻⁵", size=30, bold=True, color=RED)
        add_textbox(s19, 8.80, 1.78, 3.86, 0.62, "Sai số RMS toàn bản ghi 8.000 mẫu (đạt < 10⁻⁴), khớp sát sàn làm tròn lý thuyết 2,887×10⁻⁵.", size=11, color=DARK_TEXT, line_spacing=1.2)

        add_textbox(s19, 8.80, 2.52, 3.86, 0.60, "5,01×10⁻⁵", size=28, bold=True, color=NAVY)
        add_textbox(s19, 8.80, 3.12, 3.86, 0.62, "Sai số tuyệt đối cực đại tại mẫu n = 496 (t = 62 ms), sát mốc lý thuyết Δ/2 = 5,0×10⁻⁵.", size=11, color=DARK_TEXT, line_spacing=1.2)

        add_textbox(s19, 8.80, 3.86, 3.86, 0.56, "125 / 125", size=28, bold=True, color=TEAL)
        add_textbox(s19, 8.80, 4.44, 3.86, 0.52, "Số gói truyền–nhận thành công, 0 lỗi header và SNR STM32 đạt 20,5448 dB.", size=11, color=DARK_TEXT, line_spacing=1.2)

        add_textbox(s19, 8.80, 5.10, 3.86, 1.10,
                    "Kết luận: Đầu ra phần cứng STM32 (float32) trùng khít mô phỏng MATLAB (double). Sai số chủ yếu do làm tròn ×10.000.",
                    size=11.3, bold=True, color=RED, line_spacing=1.22)

        # SLIDE 20: ERROR DISTRIBUTION & REVERSE-IDENTIFIED TAPS
        s20 = prs.slides.add_slide(layout_body)
        set_slide_number(s20, 20)
        set_title(s20, "PHÂN TÍCH SAI SỐ VÀ ƯỚC LƯỢNG NGƯỢC HỆ SỐ FIR", size=23)

        add_pic_fit(s20, os.path.join(HINH_DIR, "11_histogram.png"), 0.42, 1.04, 6.18, 4.20)
        add_pic_fit(s20, os.path.join(HINH_DIR, "13_he_so_fir.png"), 6.72, 1.04, 6.18, 4.20)

        add_textbox(s20, 0.45, 5.26, 6.12, 0.28,
                    "Histogram sai số STM32 − MATLAB: phân bố đều trong [−5×10⁻⁵; +5×10⁻⁵].",
                    size=10.2, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)
        add_textbox(s20, 6.75, 5.26, 6.12, 0.28,
                    "51 hệ số FIR suy ngược từ dữ liệu vào/ra (lệch lớn nhất 1,05×10⁻⁵).",
                    size=10.2, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_rect(s20, 0.45, 5.62, 12.43, 0.80, fill=BG_BLUE, rounded=True)
        add_textbox(s20, 0.72, 5.66, 11.90, 0.72,
                    "Nhận xét: Sai số trung bình chỉ −3,02×10⁻⁷ (không có độ lệch hệ thống). Hồi quy bình phương tối thiểu từ 6.000 mẫu đầu (kiểm chứng trên 2.000 mẫu cuối) khôi phục chính xác mô hình FIR 51 hệ số với độ lệch tối đa 1,05×10⁻⁵.",
                    size=11.6, color=DARK_TEXT, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22)

        # ==========================================================
        # SECTION 04 — NGUYỄN MINH QUÂN (SLIDES 21–28):
        # MỞ RỘNG MONTE CARLO, ĐO HIỆU NĂNG DWT, ĐỐI CHIẾU, HẠN CHẾ & KẾT LUẬN
        # ==========================================================
        add_divider_slide(prs, layout_toc, 21, 4, "Trình bày: Nguyễn Minh Quân (20233596)")

        # SLIDE 22: MONTE CARLO (1/2) — 300 SIMULATION RUNS
        s22 = prs.slides.add_slide(layout_body)
        set_slide_number(s22, 22)
        set_title(s22, "ĐÁNH GIÁ MONTE CARLO (1/2): 300 LƯỢT MÔ PHỎNG", size=23)

        add_pic_fit(s22, os.path.join(HINH_DIR, "monte_carlo.png"), 0.42, 1.06, 6.80, 5.05)
        add_textbox(s22, 0.45, 6.14, 6.75, 0.28,
                    "Biểu đồ hộp Gain_dB (trên) và Loss_dB (dưới) của 300 bản ghi ngẫu nhiên (0 lượt clip).",
                    size=10.2, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_styled_table(
            s22, 7.42, 1.12, 5.46, 2.24,
            col_widths=[1.02, 1.24, 1.24, 0.98, 0.98],
            headers=["Nhóm", "Hữu ích", "Tone nhiễu", "Gain TB", "Loss TB"],
            rows=[
                ["A (100)", "100–800 Hz", "1,2–3,5 kHz", "17,78 dB", "0,0005 dB"],
                ["B (100)", "800–999 Hz", "1,2–3,5 kHz", "15,24 dB", "2,3619 dB"],
                ["C (100)", "100–800 Hz", "0,1–1,0 kHz", "0,91 dB",  "0,0000 dB"],
            ],
            font_size=10.5,
            highlight_row=0,
        )

        add_rect(s22, 7.42, 3.56, 5.46, 2.82, fill=BG_BLUE, rounded=True)
        add_textbox(s22, 7.68, 3.70, 4.95, 0.34, "Ba kết luận chính", size=14.5, bold=True, color=NAVY)
        add_rich_bullets(s22, 7.68, 4.10, 4.95, 2.16, [
            ("Nhóm A (dải tách biệt): ", "SNR tăng mạnh (11,14–27,87 dB), tổn hao hữu ích ≈ 0."),
            ("Nhóm B (sát fc = 1 kHz): ", "SNR vẫn tăng 15,24 dB nhưng mất TB 2,36 dB tín hiệu hữu ích (cực đại 5,77 dB)."),
            ("Nhóm C (cùng dải): ", "Lọc tần số cố định không tách được nhiễu chồng lấn (Gain TB 0,91 dB)."),
        ], size=11.4, space_after=7, line_spacing=1.22)

        # SLIDE 23: MONTE CARLO (2/2) — 15 HIL RUNS ON STM32
        s23 = prs.slides.add_slide(layout_body)
        set_slide_number(s23, 23)
        set_title(s23, "ĐÁNH GIÁ MONTE CARLO (2/2): 15 LƯỢT HIL TRÊN STM32", size=23)

        add_pic_fit(s23, os.path.join(HINH_DIR, "monte_carlo_hil.png"), 0.42, 1.06, 7.80, 5.05)
        add_textbox(s23, 0.45, 6.14, 7.75, 0.28,
                    "RMSE (trên) và sai số tuyệt đối cực đại (dưới) cho 15 lượt đại diện phân vị (5 lượt/nhóm).",
                    size=10.2, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_rect(s23, 8.46, 1.12, 4.42, 5.26, fill=BG_BLUE, rounded=True)
        add_textbox(s23, 8.70, 1.32, 3.94, 0.64, "15 / 15", size=34, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
        add_textbox(s23, 8.70, 1.94, 3.94, 0.40, "lượt HIL đại diện ĐẠT chuẩn", size=14, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

        add_rect(s23, 8.70, 2.52, 3.94, 1.36, fill=WHITE, line_color=BORDER_LT, line_pt=0.9, rounded=True)
        add_textbox(s23, 8.86, 2.62, 3.62, 0.34, "RMSE (ngưỡng < 10⁻⁴)", size=11.5, bold=True, color=RED, align=PP_ALIGN.CENTER)
        add_textbox(s23, 8.86, 2.98, 3.62, 0.42, "[2,848 ; 2,924] × 10⁻⁵", size=17, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_textbox(s23, 8.86, 3.44, 3.62, 0.34, "MaxAbs: [5,001 ; 5,028] × 10⁻⁵", size=11, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_rich_bullets(s23, 8.70, 4.10, 3.94, 2.10, [
            ("Cách chọn: ", "5 lượt mỗi nhóm A, B, C tại phân vị 0%, 25%, 50%, 75%, 100%."),
            ("Ý nghĩa: ", "STM32 thực thi chính xác thuật toán kể cả ở nhóm C khi SNR ít cải thiện."),
            ("Lưu ý phạm vi: ", "15 lượt đại diện chưa suy diễn cho toàn bộ 300 lượt chưa qua bo."),
        ], size=11.2, space_after=6, line_spacing=1.2)

        # SLIDE 24: REAL-TIME DWT BENCHMARK
        s24 = prs.slides.add_slide(layout_body)
        set_slide_number(s24, 24)
        set_title(s24, "ĐO HIỆU NĂNG THỜI GIAN THỰC (DWT->CYCCNT, 96 MHz)", size=22.5)

        add_pic_fit(s24, os.path.join(HINH_DIR, "benchmark_dwt.png"), 0.42, 1.08, 7.65, 5.05)
        add_textbox(s24, 0.45, 6.16, 7.60, 0.30,
                    "Ngân sách ở fs = 8 kHz: 125 µs/mẫu (12.000 chu kỳ/mẫu, 768.000 chu kỳ/khối 64 mẫu).",
                    size=10, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

        add_styled_table(
            s24, 8.26, 1.12, 4.62, 1.88,
            col_widths=[1.48, 1.57, 1.57],
            headers=["Chỉ số", "Hard-float", "Soft-float"],
            rows=[
                ["Trung vị/khối", "59.816 cyc", "365.903 cyc"],
                ["Cực đại/khối",  "59.824 cyc", "369.560 cyc"],
                ["Thời gian/mẫu", "9,74 µs",    "59,55 µs"],
                ["Tải đỉnh",      "7,79%",      "48,12%"],
            ],
            font_size=10.5,
            highlight_row=2,
        )

        add_rect(s24, 8.26, 3.22, 4.62, 3.22, fill=BG_BLUE, rounded=True)
        add_textbox(s24, 8.50, 3.36, 4.14, 0.62, "6,12×", size=34, bold=True, color=RED, align=PP_ALIGN.CENTER)
        add_textbox(s24, 8.50, 3.98, 4.14, 0.40, "Tăng tốc nhờ FPU cứng fpv4-sp-d16", size=12, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_rich_bullets(s24, 8.50, 4.46, 4.14, 1.84, [
            ("Dư địa CPU lớn: ", "Chỉ dùng 7,79% quỹ 125 µs (còn dư > 92% cho ADC, truyền thông)."),
            ("Phạm vi đo: ", "Gồm đổi ADC, FIR (% 51), scale ×10.000, làm tròn và xếp byte."),
            ("Lưu ý block 0: ", "Soft-float nhanh hơn ~12% ở gói đầu do firHistory = 0 → dùng trung vị."),
        ], size=10.5, space_after=4.5, line_spacing=1.18)

        # SLIDE 25: BENCHMARK COMPARISON WITH ST ANs & IEEE PAPERS
        s25 = prs.slides.add_slide(layout_body)
        set_slide_number(s25, 25)
        set_title(s25, "ĐỐI CHIẾU VỚI TÀI LIỆU CHUẨN HÃNG VÀ BÀI BÁO IEEE", size=23)

        add_styled_table(
            s25, 0.48, 1.24, 12.37, 4.10,
            col_widths=[2.45, 3.20, 3.55, 3.17],
            headers=["Tiêu chí đối chiếu", "Đề tài hiện tại\n(STM32F411 @ 96 MHz)", "Tài liệu chuẩn hãng &\nnghiên cứu IEEE", "Nhận xét kỹ thuật"],
            rows=[
                ["Chu kỳ / tap / mẫu",
                 "934,6 chu kỳ/mẫu ≈ 18,3 chu kỳ/tap\n(C trực tiếp, % 51, 2 VDIV, đóng gói)",
                 "ST AN4841 (Hình 12, tr. 20):\narm_fir_f32 (-O3, 29 tap, 320 mẫu)\n→ 23.483 cyc ≈ 2,53 chu kỳ/tap",
                 "Tải đỉnh vẫn chỉ 7,79%; dư địa tối ưu thêm ~5–7× nếu chuyển sang CMSIS-DSP."],
                ["Tăng tốc FPU\n(Hard vs Soft)",
                 "6,12× (9,74 µs vs 59,55 µs)\ntrên vòng đo hỗn hợp số thực + nguyên",
                 "ST AN4044 (Bảng 8 tr. 16, Bảng 10 tr. 22):\ntác vụ thuần float trên STM32F4\ntăng tốc 12,20× – 12,71×",
                 "Nhất quán định luật Amdahl do vùng đo chứa các lệnh số nguyên (% 51, ghép/tách byte)."],
                ["Quy trình FIR/IIR &\nsai số lượng tử hóa",
                 "MATLAB → header .h;\nRMSE = 2,880×10⁻⁵\n(sàn lý thuyết 2,887×10⁻⁵)",
                 "Sim, Lendek, Dobra\n(IEEE AQTR 2022; ICSTCC 2023):\nADC 12-bit, σ² = q²/12, sai số bậc 10⁻⁴",
                 "Quy trình thiết kế và mô hình sai số lượng tử khớp chuẩn công bố IEEE cùng dòng."],
            ],
            font_size=11.5,
            col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT],
        )

        add_rect(s25, 0.48, 5.58, 12.37, 0.80, fill=BG_BLUE, rounded=True)
        add_textbox(s25, 0.78, 5.62, 11.77, 0.72,
                    "Kết luận đối chiếu: Cả hiệu năng CPU, hệ số tăng tốc FPU lẫn mô hình sai số lượng tử hóa đều nhất quán với ST AN4841/AN4044 và các bài báo IEEE. Kiểm chứng HIL số bổ sung khả năng đo RMSE chính xác tới 10⁻⁵ theo từng mẫu.",
                    size=12.5, bold=True, color=NAVY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22)

        # SLIDE 26: SYSTEM LIMITATIONS
        s26 = prs.slides.add_slide(layout_body)
        set_slide_number(s26, 26)
        set_title(s26, "HẠN CHẾ CỦA HỆ THỐNG HIỆN TẠI", size=24)

        lims = [
            ("1", "Đầu vào ADC vẫn ở mức mô phỏng",
             "Kiểm chứng HIL truyền mã ADC 12-bit từ MATLAB để có tín hiệu sạch tham chiếu; chưa thu trực tiếp điện áp analog qua chân ADC1 + TIM3 + DMA."),
            ("2", "Độ bền vững khung truyền cần gia cố",
             "Firmware chưa có mã kiểm tra CRC/checksum, chưa có inter-byte timeout tự phục hồi và vẫn truyền byte rác vào parser khi phát sinh cờ lỗi."),
            ("3", "Chi tiết nhỏ ở phép đo DWT",
             "Bản firmware đo dùng chung header 'OUT1' (chưa gắn cờ phân biệt hard/soft) và chưa tạm khóa ngắt SysTick (1 ms) quanh đoạn đo."),
            ("4", "Vòng lặp tích chập chưa tối ưu SIMD",
             "Phép chia dư (% 51) được lặp 51 lần/mẫu; thay bằng con trỏ xoay vòng hoặc CMSIS-DSP arm_fir_f32() sẽ còn giảm mạnh số chu kỳ CPU."),
        ]
        for idx, (num, title_l, desc_l) in enumerate(lims):
            ly = 1.18 + idx * 1.30
            add_rect(s26, 0.45, ly, 12.43, 1.12, fill=BG_BLUE, rounded=True)
            add_oval(s26, 0.78, ly + 0.24, 0.64, fill=NAVY if idx % 2 == 0 else RED, text=num, font_size=16)
            add_textbox(s26, 1.72, ly + 0.14, 10.85, 0.36, title_l, size=15, bold=True, color=NAVY)
            add_textbox(s26, 1.72, ly + 0.50, 10.85, 0.52, desc_l, size=12.4, color=DARK_TEXT, line_spacing=1.18)

        # SLIDE 27: CONCLUSIONS & FUTURE WORK
        s27 = prs.slides.add_slide(layout_body)
        set_slide_number(s27, 27)
        set_title(s27, "KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", size=24)

        add_rect(s27, 0.45, 1.18, 6.05, 4.98, fill=BG_BLUE, rounded=True)
        add_rect(s27, 0.45, 1.18, 6.05, 0.64, fill=NAVY, rounded=False)
        add_textbox(s27, 0.45, 1.22, 6.05, 0.56, "Kết quả đạt được", size=19, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_rich_bullets(s27, 0.75, 2.08, 5.45, 3.85, [
            ("", "Thiết kế FIR Hamming bậc 50 trên MATLAB: gợn 0,314 dB, suy hao 60,95 dB @ 2 kHz, SNR tăng +16,01 dB."),
            ("", "So sánh 7 thiết kế khẳng định ưu thế pha tuyến tính của Hamming50; firmware chỉ chiếm 5.548 B Flash."),
            ("", "Thực thi trên STM32F411CEU6 đạt RMSE = 2,88×10⁻⁵ trên 8.000 mẫu (khớp sàn làm tròn lý thuyết 2,887×10⁻⁵)."),
            ("", "15/15 lượt Monte Carlo HIL đạt chuẩn; FPU cứng nhanh gấp 6,12× (9,74 µs/mẫu, tải đỉnh 7,79%)."),
        ], size=13.2, space_after=14, line_spacing=1.24)

        add_rect(s27, 6.83, 1.18, 6.05, 4.98, fill=BG_RED, rounded=True)
        add_rect(s27, 6.83, 1.18, 6.05, 0.64, fill=RED, rounded=False)
        add_textbox(s27, 6.83, 1.22, 6.05, 0.56, "Hướng phát triển", size=19, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_rich_bullets(s27, 7.13, 2.08, 5.45, 3.85, [
            ("", "Tích hợp TIM3 + ADC1 + DMA để thu mẫu tín hiệu analog thật ở 8 kHz và xuất ra DAC/PWM."),
            ("", "Tối ưu tốc độ với CMSIS-DSP arm_fir_f32() và mở rộng cho bộ lọc bậc lớn (N ≥ 200)."),
            ("", "Bổ sung CRC-16, timeout tự phục hồi và truyền/nhận ngắt/DMA nâng độ bền vững."),
            ("", "Nghiên cứu lọc thích nghi (LMS/NLMS) để xử lý nhiễu chồng lấn trong dải thông (nhóm C)."),
        ], size=13.2, space_after=14, line_spacing=1.24)

        # SLIDE 28: THANK YOU
        s28 = prs.slides.add_slide(layout_end)
        set_slide_number(s28, 28)
        add_textbox(s28, 5.85, 2.96, 6.45, 1.12, "THANK YOU !",
                    size=52, bold=True, color=RED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s28, 5.85, 4.18, 6.45, 0.56,
                    "Cảm ơn GS.TS. Nguyễn Văn Đức và các bạn đã lắng nghe!",
                    size=17, bold=False, color=NAVY, align=PP_ALIGN.CENTER)

        prs.save(OUT_PPTX)
        print(f"SAVED: {OUT_PPTX} ({len(prs.slides)} slides, {os.path.getsize(OUT_PPTX):,} bytes)")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
