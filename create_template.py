"""
Script untuk membuat template invoice_template.docx
Jalankan sekali: python create_template.py
"""
from docx import Document
from docx.shared import Mm, Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def set_cell_bg(cell, hex_color):
    """Set background color for a table cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def set_cell_border(cell, **kwargs):
    """Set border for table cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        if edge in kwargs:
            tag = OxmlElement(f'w:{edge}')
            for k, v in kwargs[edge].items():
                tag.set(qn(f'w:{k}'), v)
            tcBorders.append(tag)
    tcPr.append(tcBorders)


def set_col_width(table, col_idx, width_mm):
    for row in table.rows:
        row.cells[col_idx].width = Mm(width_mm)


def add_paragraph_with_format(cell, text, bold=False, font_size=9,
                               color=None, align=WD_ALIGN_PARAGRAPH.LEFT,
                               space_before=0, space_after=0):
    para = cell.paragraphs[0] if cell.paragraphs else cell.add_paragraph()
    para.clear()
    run = para.add_run(text)
    run.bold = bold
    run.font.size = Pt(font_size)
    if color:
        run.font.color.rgb = RGBColor(*color)
    para.alignment = align
    para.paragraph_format.space_before = Pt(space_before)
    para.paragraph_format.space_after = Pt(space_after)
    return para


def create_invoice_template():
    doc = Document()

    # Page margins
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(14)
    section.bottom_margin = Mm(14)
    section.left_margin = Mm(14)
    section.right_margin = Mm(14)

    # ---- HEADER TABLE: Logo | Date ----
    header_tbl = doc.add_table(rows=1, cols=2)
    header_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_tbl.style = 'Table Grid'

    # Remove borders on header table
    for row in header_tbl.rows:
        for cell in row.cells:
            set_cell_border(cell,
                top={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
                bottom={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
                left={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
                right={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
            )

    # Logo cell
    logo_cell = header_tbl.cell(0, 0)
    logo_para = logo_cell.paragraphs[0]
    logo_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = logo_para.add_run()
    run.add_picture(os.path.join(BASE_DIR, 'static', 'images', 'logoperusahaan.png'), width=Mm(35))

    # Date cell - use docxtpl tag
    date_cell = header_tbl.cell(0, 1)
    date_cell.paragraphs[0].clear()
    p = date_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run('Tanggal Invoice')
    r.font.size = Pt(7)
    r.font.color.rgb = RGBColor(100, 100, 100)

    p2 = date_cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r2 = p2.add_run('{{tanggal}}')
    r2.bold = True
    r2.font.size = Pt(13)
    r2.font.color.rgb = RGBColor(26, 35, 126)

    p3 = date_cell.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r3 = p3.add_run('INVOICE')
    r3.bold = True
    r3.font.size = Pt(10)
    r3.font.color.rgb = RGBColor(255, 255, 255)
    # We can't do background color on run easily; use shading on a new cell trick

    # Add horizontal line (paragraph border)
    doc.add_paragraph()  # spacing

    # ---- COMPANY + BILL TO TABLE ----
    info_tbl = doc.add_table(rows=1, cols=2)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_tbl.style = 'Table Grid'

    for row in info_tbl.rows:
        for cell in row.cells:
            set_cell_border(cell,
                top={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
                bottom={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
                left={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
                right={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
            )

    # Company info
    company_cell = info_tbl.cell(0, 0)
    p = company_cell.paragraphs[0]
    p.clear()
    r = p.add_run('ANGGA TRANSPORT')
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(26, 35, 126)

    lines = [
        'Jl. Sidokabul Gg. Abimanyu, Sorosutan,',
        'Kec. Umbulharjo, Kota Yogyakarta,',
        'Daerah Istimewa Yogyakarta 55162',
        'Telp: 0822-2598-8878',
        'Email: Sumarno.17051974@gmail.com',
    ]
    for line in lines:
        p2 = company_cell.add_paragraph()
        r2 = p2.add_run(line)
        r2.font.size = Pt(8)
        r2.font.color.rgb = RGBColor(70, 70, 70)

    # Bill-to cell
    bill_cell = info_tbl.cell(0, 1)
    set_cell_bg(bill_cell, 'E8EDFF')
    set_cell_border(bill_cell,
        left={'val': 'thick', 'sz': '18', 'space': '0', 'color': '1A237E'},
    )

    p = bill_cell.paragraphs[0]
    p.clear()
    r = p.add_run('TAGIHAN UNTUK')
    r.bold = True
    r.font.size = Pt(7)
    r.font.color.rgb = RGBColor(26, 35, 126)

    p2 = bill_cell.add_paragraph()
    r2 = p2.add_run('{{nama_penyewa}}')
    r2.bold = True
    r2.font.size = Pt(11)

    p3 = bill_cell.add_paragraph()
    r3 = p3.add_run('{{alamat_penyewa}}')
    r3.font.size = Pt(8)

    p4 = bill_cell.add_paragraph()
    r4 = p4.add_run('{{telp_penyewa}}')
    r4.font.size = Pt(8)

    doc.add_paragraph()  # spacing

    # ---- ITEMS TABLE ----
    items_tbl = doc.add_table(rows=2, cols=6)
    items_tbl.style = 'Table Grid'
    items_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    headers = ['Kendaraan', 'Tanggal Sewa', 'Driver', 'Qty', 'Harga / Unit', 'Total']
    header_row = items_tbl.rows[0]
    for i, h in enumerate(headers):
        cell = header_row.cells[i]
        set_cell_bg(cell, '1A237E')
        p = cell.paragraphs[0]
        p.clear()
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Jinja2 loop row for docxtpl
    data_row = items_tbl.rows[1]
    tags = [
        '{{item.kendaraan}}',
        '{{item.tanggal_sewa}}',
        '{{item.driver}}',
        '{{item.qty}}',
        '{{item.harga}}',
        '{{item.total}}',
    ]
    aligns = [
        WD_ALIGN_PARAGRAPH.LEFT,
        WD_ALIGN_PARAGRAPH.CENTER,
        WD_ALIGN_PARAGRAPH.LEFT,
        WD_ALIGN_PARAGRAPH.CENTER,
        WD_ALIGN_PARAGRAPH.RIGHT,
        WD_ALIGN_PARAGRAPH.RIGHT,
    ]

    # Add the loop tag before the row
    first_cell = data_row.cells[0]
    p = first_cell.paragraphs[0]
    p.clear()
    r = p.add_run('{%tr for item in items %}{{item.kendaraan}}')
    r.font.size = Pt(9)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    for i in range(1, 6):
        cell = data_row.cells[i]
        p = cell.paragraphs[0]
        p.clear()
        tag = tags[i]
        if i == 5:
            tag += '{%tr endfor %}'
        r = p.add_run(tag)
        r.font.size = Pt(9)
        p.alignment = aligns[i]

    # ---- TOTAL ROW ----
    total_para = doc.add_paragraph()
    total_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = total_para.add_run('TOTAL TAGIHAN:  ')
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(26, 35, 126)

    r2 = total_para.add_run('{{grand_total}}')
    r2.bold = True
    r2.font.size = Pt(13)
    r2.font.color.rgb = RGBColor(26, 35, 126)

    doc.add_paragraph()  # spacing

    # ---- FOOTER: KETERANGAN + BANK + TTD ----
    footer_tbl = doc.add_table(rows=1, cols=2)
    footer_tbl.style = 'Table Grid'
    footer_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for row in footer_tbl.rows:
        for cell in row.cells:
            set_cell_border(cell,
                top={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
                bottom={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
                left={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
                right={'val': 'none', 'sz': '0', 'space': '0', 'color': 'auto'},
            )

    # Left: Keterangan + Bank
    left_cell = footer_tbl.cell(0, 0)
    p = left_cell.paragraphs[0]
    p.clear()
    r = p.add_run('Keterangan')
    r.bold = True
    r.font.size = Pt(8)
    r.font.color.rgb = RGBColor(26, 35, 126)

    p2 = left_cell.add_paragraph()
    r2 = p2.add_run('{{keterangan}}')
    r2.font.size = Pt(8)

    p3 = left_cell.add_paragraph()
    r3 = p3.add_run('Informasi Pembayaran')
    r3.bold = True
    r3.font.size = Pt(8)
    r3.font.color.rgb = RGBColor(26, 35, 126)

    p4 = left_cell.add_paragraph()
    r4 = p4.add_run('Bank BCA  |  4451274966  |  a.n. Sumarno')
    r4.font.size = Pt(9)

    p5 = left_cell.add_paragraph()
    r5 = p5.add_run('Bank Mandiri  |  1370023363290  |  a.n. Sumarno')
    r5.font.size = Pt(9)

    # Right: TTD
    right_cell = footer_tbl.cell(0, 1)
    p = right_cell.paragraphs[0]
    p.clear()
    r = p.add_run('Hormat Kami,')
    r.font.size = Pt(8)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p2 = right_cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run('ANGGA TRANSPORT')
    r2.bold = True
    r2.font.size = Pt(9)

    # TTD image placeholder via docxtpl
    p3 = right_cell.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run('{{ttd}}')
    r3.font.size = Pt(9)

    p4 = right_cell.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r4 = p4.add_run('Sumarno')
    r4.bold = True
    r4.font.size = Pt(9)

    p5 = right_cell.add_paragraph()
    p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r5 = p5.add_run('Pemilik / Owner')
    r5.font.size = Pt(8)
    r5.font.color.rgb = RGBColor(100, 100, 100)

    out_path = os.path.join(BASE_DIR, 'invoice_template.docx')
    doc.save(out_path)
    print(f"✅ Template berhasil dibuat: {out_path}")


if __name__ == '__main__':
    create_invoice_template()
