from flask import Flask, render_template, request, send_file, jsonify, make_response
from urllib.parse import quote
import os, io, sqlite3, json
from datetime import datetime
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, 'static', 'images', 'logoperusahaan.png')
TTD_PATH  = os.path.join(BASE_DIR, 'static', 'images', 'ttdperusahaan.png')
DB_PATH   = os.path.join(BASE_DIR, 'history.db')

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS invoices (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at     TEXT DEFAULT (datetime('now','localtime')),
                nama_penyewa   TEXT,
                kendaraan_list TEXT,
                data_json      TEXT
            )
        ''')

init_db()

MONTHS = ['Januari','Februari','Maret','April','Mei','Juni',
          'Juli','Agustus','September','Oktober','November','Desember']

# ── helpers ──────────────────────────────────────────────────────────────────

def format_rupiah(amount):
    try:
        return "Rp {:,.0f}".format(float(amount)).replace(",", ".")
    except:
        return "Rp 0"

def format_date_range(mulai, selesai):
    def fmt(s):
        d = datetime.strptime(s, '%Y-%m-%d')
        return d, d.day, MONTHS[d.month-1], d.year
    try:
        if not mulai: return '-'
        if not selesai or mulai == selesai:
            d,day,mon,yr = fmt(mulai)
            return f"{day} {mon} {yr}"
        d1,day1,mon1,yr1 = fmt(mulai)
        d2,day2,mon2,yr2 = fmt(selesai)
        if yr1==yr2 and mon1==mon2:
            return f"{day1} - {day2} {mon1} {yr1}"
        elif yr1==yr2:
            return f"{day1} {mon1} - {day2} {mon2} {yr1}"
        else:
            return f"{day1} {mon1} {yr1} - {day2} {mon2} {yr2}"
    except:
        return mulai or '-'

def process_items(raw_items):
    items, grand_total = [], 0
    for item in raw_items:
        try:
            qty   = int(item.get('qty', 1))
            harga = float(str(item.get('harga', 0)).replace('.','').replace(',',''))

            # Hitung jumlah hari sewa
            mulai   = item.get('tanggal_mulai', '')
            selesai = item.get('tanggal_selesai', '')
            if mulai and selesai:
                d1 = datetime.strptime(mulai, '%Y-%m-%d')
                d2 = datetime.strptime(selesai, '%Y-%m-%d')
                diff = (d2 - d1).days
                hari = max(diff + 1, 1)   # inklusif kedua ujung
            else:
                hari = 1

            total = qty * harga * hari
            grand_total += total
            tanggal_sewa = format_date_range(mulai, selesai)
            items.append({
                'kendaraan'   : item.get('kendaraan',''),
                'tanggal_sewa': tanggal_sewa,
                'driver'      : item.get('driver',''),
                'qty'         : qty,
                'hari'        : hari,
                'harga'       : format_rupiah(harga),
                'total'       : format_rupiah(total),
            })
        except Exception as e:
            items.append(item)
    return items, grand_total


def process_extras(raw_extras):
    """Proses biaya tambahan (lainnya) dan kembalikan list + jumlah total."""
    extras, total = [], 0
    for ex in raw_extras:
        try:
            nominal = float(str(ex.get('nominal', 0)).replace('.','').replace(',',''))
            total  += nominal
            extras.append({
                'label'  : ex.get('label', 'Lainnya'),
                'nominal': format_rupiah(nominal),
            })
        except:
            pass
    return extras, total

# ── docx builder (programmatic, no template file needed) ─────────────────────

def _set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd  = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def _no_borders(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    bdr  = OxmlElement('w:tcBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        tag = OxmlElement(f'w:{edge}')
        tag.set(qn('w:val'), 'none')
        tag.set(qn('w:sz'), '0')
        tag.set(qn('w:space'), '0')
        tag.set(qn('w:color'), 'auto')
        bdr.append(tag)
    tcPr.append(bdr)

def _left_border_blue(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    bdr  = OxmlElement('w:tcBorders')
    for edge in ('top','right','bottom'):
        tag = OxmlElement(f'w:{edge}')
        tag.set(qn('w:val'), 'none')
        tag.set(qn('w:sz'), '0')
        tag.set(qn('w:space'), '0')
        tag.set(qn('w:color'), 'auto')
        bdr.append(tag)
    left = OxmlElement('w:left')
    left.set(qn('w:val'), 'thick')
    left.set(qn('w:sz'), '18')
    left.set(qn('w:space'), '0')
    left.set(qn('w:color'), '1A237E')
    bdr.append(left)
    tcPr.append(bdr)

def _run(para, text, bold=False, size=9, rgb=None):
    run = para.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    if rgb:
        run.font.color.rgb = RGBColor(*rgb)
    return run

def _p(cell, idx=0):
    while len(cell.paragraphs) <= idx:
        cell.add_paragraph()
    return cell.paragraphs[idx]

def build_docx(data, items, extras, grand_total):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210); sec.page_height = Mm(297)
    sec.top_margin = Mm(14);  sec.bottom_margin = Mm(14)
    sec.left_margin = Mm(14); sec.right_margin = Mm(14)
    doc.styles['Normal'].paragraph_format.space_before = Pt(0)
    doc.styles['Normal'].paragraph_format.space_after  = Pt(0)

    # ── HEADER: logo | date ──
    ht = doc.add_table(1, 2)
    ht.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c in ht.rows[0].cells: _no_borders(c)
    ht.rows[0].cells[0].width = Mm(91)
    ht.rows[0].cells[1].width = Mm(91)

    lc = ht.cell(0,0)
    lp = lc.paragraphs[0]
    lp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if os.path.exists(LOGO_PATH):
        lp.add_run().add_picture(LOGO_PATH, width=Mm(35))

    dc = ht.cell(0,1)
    p1 = dc.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _run(p1, 'Tanggal Invoice', size=7, rgb=(100,100,100))
    p2 = dc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _run(p2, data.get('tanggal',''), bold=True, size=13, rgb=(26,35,126))
    p3 = dc.add_paragraph(); p3.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _run(p3, 'INVOICE', bold=True, size=10, rgb=(26,35,126))

    # separator
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(6)
    sp.paragraph_format.space_after  = Pt(6)
    pPr = sp._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bot = OxmlElement('w:bottom')
    bot.set(qn('w:val'), 'single'); bot.set(qn('w:sz'), '12')
    bot.set(qn('w:space'), '1');    bot.set(qn('w:color'), '1A237E')
    pBdr.append(bot); pPr.append(pBdr)

    # ── COMPANY + BILL TO ──
    it = doc.add_table(1, 2)
    it.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c in it.rows[0].cells: _no_borders(c)
    co = it.cell(0,0); co.width = Mm(88)
    bi = it.cell(0,1); bi.width = Mm(94)

    p = co.paragraphs[0]; p.paragraph_format.space_after = Pt(3)
    _run(p, 'ANGGA TRANSPORT', bold=True, size=14, rgb=(26,35,126))
    for line in ['Jl. Sidokabul Gg. Abimanyu, Sorosutan,',
                 'Kec. Umbulharjo, Kota Yogyakarta,',
                 'Daerah Istimewa Yogyakarta 55162',
                 'Telp: 0822-2598-8878',
                 'Email: Sumarno.17051974@gmail.com']:
        px = co.add_paragraph(); px.paragraph_format.space_after = Pt(0)
        _run(px, line, size=8, rgb=(70,70,70))

    _set_cell_bg(bi, 'E8EDFF'); _left_border_blue(bi)
    bp = bi.paragraphs[0]; bp.paragraph_format.space_after = Pt(3)
    _run(bp, 'TAGIHAN UNTUK', bold=True, size=7, rgb=(26,35,126))
    bp2 = bi.add_paragraph(); bp2.paragraph_format.space_after = Pt(2)
    _run(bp2, data.get('nama_penyewa',''), bold=True, size=11)
    if data.get('alamat_penyewa'):
        bp3 = bi.add_paragraph()
        _run(bp3, data.get('alamat_penyewa',''), size=8, rgb=(80,80,80))
    if data.get('telp_penyewa'):
        bp4 = bi.add_paragraph()
        _run(bp4, 'Telp: '+data.get('telp_penyewa',''), size=8, rgb=(80,80,80))

    sp2 = doc.add_paragraph(); sp2.paragraph_format.space_after = Pt(6)

    # ── ITEMS TABLE ──
    col_w = [40, 35, 32, 12, 30, 33]
    hdrs  = ['Kendaraan','Tanggal Sewa','Driver','Qty','Harga / Unit','Total']
    aligns= [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
             WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
             WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT]

    tbl = doc.add_table(1, 6)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hr  = tbl.rows[0]
    for i,(h,w,a) in enumerate(zip(hdrs,col_w,aligns)):
        c = hr.cells[i]; c.width = Mm(w)
        _set_cell_bg(c, '1A237E')
        p = c.paragraphs[0]; p.alignment = a
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after  = Pt(4)
        _run(p, h, bold=True, size=8, rgb=(255,255,255))

    for idx, item in enumerate(items):
        row = tbl.add_row()
        bg  = 'F7F9FF' if idx % 2 == 1 else 'FFFFFF'
        vals = [item.get('kendaraan',''), item.get('tanggal_sewa',''),
                item.get('driver',''), str(item.get('qty','')),
                item.get('harga',''), item.get('total','')]
        for i,(v,w,a) in enumerate(zip(vals,col_w,aligns)):
            c = row.cells[i]; c.width = Mm(w)
            if bg != 'FFFFFF': _set_cell_bg(c, bg)
            p = c.paragraphs[0]; p.alignment = a
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after  = Pt(3)
            _run(p, v, bold=(i in [0,5]), size=9)

    sp3 = doc.add_paragraph(); sp3.paragraph_format.space_after = Pt(2)

    # ── EXTRAS (Lainnya) ──
    for ex in (extras or []):
        ep = doc.add_paragraph(); ep.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        ep.paragraph_format.space_after = Pt(2)
        label   = ex.get('label', 'Lainnya') or 'Lainnya'
        nominal = ex.get('nominal', 'Rp 0')
        _run(ep, f'{label}:   ', size=9, rgb=(80,80,80))
        _run(ep, nominal, bold=True, size=9, rgb=(40,40,40))

    sp3b = doc.add_paragraph(); sp3b.paragraph_format.space_after = Pt(4)

    # total
    tp = doc.add_paragraph(); tp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _run(tp, 'TOTAL TAGIHAN:   ', bold=True, size=10, rgb=(26,35,126))
    _run(tp, format_rupiah(grand_total), bold=True, size=13, rgb=(26,35,126))

    sp4 = doc.add_paragraph(); sp4.paragraph_format.space_after = Pt(8)

    # ── FOOTER: keterangan+bank | ttd ──
    ft = doc.add_table(1, 2)
    ft.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c in ft.rows[0].cells: _no_borders(c)
    lc2 = ft.cell(0,0); lc2.width = Mm(115)
    rc  = ft.cell(0,1); rc.width  = Mm(67)

    if data.get('keterangan'):
        pk = lc2.paragraphs[0]; pk.paragraph_format.space_after = Pt(2)
        _run(pk, 'Keterangan', bold=True, size=8, rgb=(26,35,126))
        pk2 = lc2.add_paragraph(); pk2.paragraph_format.space_after = Pt(6)
        _run(pk2, data.get('keterangan',''), size=8, rgb=(60,60,60))
        pbank = lc2.add_paragraph()
    else:
        pbank = lc2.paragraphs[0]
    pbank.paragraph_format.space_after = Pt(4)
    _run(pbank, 'Informasi Pembayaran', bold=True, size=8, rgb=(26,35,126))
    pb1 = lc2.add_paragraph(); pb1.paragraph_format.space_after = Pt(2)
    _run(pb1, 'Bank BCA  |  4451274966  |  a.n. Sumarno', size=9)
    pb2 = lc2.add_paragraph()
    _run(pb2, 'Bank Mandiri  |  1370023363290  |  a.n. Sumarno', size=9)

    rp1 = rc.paragraphs[0]; rp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _run(rp1, 'Hormat Kami,', size=8, rgb=(100,100,100))
    rp2 = rc.add_paragraph(); rp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _run(rp2, 'ANGGA TRANSPORT', bold=True, size=9)
    if os.path.exists(TTD_PATH):
        rp3 = rc.add_paragraph(); rp3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rp3.add_run().add_picture(TTD_PATH, width=Mm(38))
    rp4 = rc.add_paragraph(); rp4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _run(rp4, 'Sumarno', bold=True, size=9)
    rp5 = rc.add_paragraph(); rp5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _run(rp5, 'Pemilik / Owner', size=8, rgb=(100,100,100))

    return doc

# ── routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    today = datetime.now().strftime('%d %B %Y')
    return render_template('index.html', today=today)

# ── history routes ────────────────────────────────────────────────────────────

@app.route('/history', methods=['GET'])
def get_history():
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            'SELECT id, created_at, nama_penyewa, kendaraan_list FROM invoices ORDER BY created_at DESC'
        ).fetchall()
    return jsonify([{
        'id': r[0], 'created_at': r[1],
        'nama_penyewa': r[2], 'kendaraan_list': r[3]
    } for r in rows])

@app.route('/history/<int:inv_id>', methods=['GET'])
def get_history_item(inv_id):
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute('SELECT data_json FROM invoices WHERE id=?', (inv_id,)).fetchone()
    if not row:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(json.loads(row[0]))

@app.route('/history/save', methods=['POST'])
def save_history():
    data = request.get_json()
    nama   = data.get('nama_penyewa', 'Tanpa Nama') or 'Tanpa Nama'
    kend   = ', '.join([i.get('kendaraan','') for i in data.get('items',[]) if i.get('kendaraan')])
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            'INSERT INTO invoices (nama_penyewa, kendaraan_list, data_json) VALUES (?,?,?)',
            (nama, kend, json.dumps(data, ensure_ascii=False))
        )
    return jsonify({'success': True})

@app.route('/history/<int:inv_id>', methods=['DELETE'])
def delete_history_item(inv_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('DELETE FROM invoices WHERE id=?', (inv_id,))
    return jsonify({'success': True})

@app.route('/history/all', methods=['DELETE'])
def clear_history():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('DELETE FROM invoices')
    return jsonify({'success': True})

@app.route('/preview', methods=['POST'])
def preview():
    data  = request.get_json()
    items, items_total  = process_items(data.get('items', []))
    extras, extras_total = process_extras(data.get('extras', []))

    # Grand total: gunakan override jika ada, jika tidak pakai kalkulasi
    override = data.get('total_tagihan_override')
    if override is not None and override > 0:
        grand_total = override
    else:
        grand_total = items_total + extras_total

    data['items']       = items
    data['extras']      = extras
    data['grand_total'] = format_rupiah(grand_total)
    return jsonify(data)

# ── helpers filename ──────────────────────────────────────────────────────────

def generate_filename(data, items):
    """Buat nama file dinamis: INVOICE {Nama Penyewa} {Tanggal} ({Kendaraan})"""
    import re
    nama     = data.get('nama_penyewa', '').strip()
    tanggal  = items[0].get('tanggal_sewa', '').strip() if items else ''
    kendaraan_list = [i.get('kendaraan', '').strip() for i in items if i.get('kendaraan','').strip()]
    kendaraan = ', '.join(kendaraan_list)

    parts = ['INVOICE']
    if nama:      parts.append(nama)
    if tanggal:   parts.append(tanggal)
    if kendaraan: parts.append(f'({kendaraan})')

    filename = ' '.join(parts)
    # Hapus karakter yang tidak valid untuk nama file
    filename = re.sub(r'[\\/:*?"<>|]', '', filename)
    filename = filename.strip() or 'Invoice_ANGGA_TRANSPORT'
    return filename


def make_download_response(data_bytes, mimetype, filename):
    """Buat response dengan Content-Disposition RFC 5987 — kompatibel semua browser mobile."""
    response = make_response(data_bytes)
    response.headers['Content-Type'] = mimetype
    response.headers['Content-Length'] = len(data_bytes)
    # RFC 5987: filename*=UTF-8''<percent-encoded> — didukung Chrome, Safari, Firefox, Samsung
    encoded = quote(filename.encode('utf-8'), safe=' ()-_.,&')
    # Fallback ASCII untuk browser lama (ganti karakter non-ASCII dengan _)
    ascii_fallback = filename.encode('ascii', errors='replace').decode('ascii').replace('?', '_')
    response.headers['Content-Disposition'] = (
        f'attachment; filename="{ascii_fallback}"; '
        f"filename*=UTF-8''{encoded}"
    )
    return response

@app.route('/download/pdf', methods=['POST'])
def download_pdf():
    try:
        import tempfile, subprocess, shutil

        data  = request.get_json()
        items, items_total  = process_items(data.get('items', []))
        extras, extras_total = process_extras(data.get('extras', []))
        override = data.get('total_tagihan_override')
        grand_total = override if (override and override > 0) else (items_total + extras_total)
        doc = build_docx(data, items, extras, grand_total)

        # Nama file dinamis
        fname = generate_filename(data, items) + '.pdf'

        # Folder temp terisolasi
        tmpdir   = tempfile.mkdtemp()
        tmp_docx = os.path.join(tmpdir, 'invoice.docx')
        tmp_pdf  = os.path.join(tmpdir, 'invoice.pdf')

        try:
            doc.save(tmp_docx)
            pdf_bytes = None

            # ── METODE 1: LibreOffice (PythonAnywhere / Linux / Mac) ──
            # Cek path umum terlebih dahulu, lalu pakai shutil.which sebagai fallback
            lo_paths = [
                '/usr/bin/libreoffice',      # PythonAnywhere
                '/usr/lib/libreoffice/program/soffice',
                shutil.which('libreoffice'),
                shutil.which('soffice'),
            ]
            lo_cmd = next((p for p in lo_paths if p and os.path.isfile(p)), None)

            if lo_cmd:
                result = subprocess.run(
                    [lo_cmd, '--headless', '--convert-to', 'pdf',
                     '--outdir', tmpdir, tmp_docx],
                    capture_output=True, text=True, timeout=60
                )
                if result.returncode == 0 and os.path.exists(tmp_pdf):
                    with open(tmp_pdf, 'rb') as f:
                        pdf_bytes = f.read()

            # ── METODE 2: docx2pdf via MS Word (Windows lokal) ──
            if pdf_bytes is None:
                try:
                    from docx2pdf import convert
                    convert(tmp_docx, tmp_pdf)
                    if os.path.exists(tmp_pdf):
                        with open(tmp_pdf, 'rb') as f:
                            pdf_bytes = f.read()
                except Exception:
                    pass

            if pdf_bytes is None:
                return jsonify({
                    'error': (
                        'PDF tidak dapat dibuat. '
                        'Server memerlukan LibreOffice. '
                        'Cek: which libreoffice di console PythonAnywhere.'
                    )
                }), 500

            return make_download_response(
                pdf_bytes,
                'application/pdf',
                generate_filename(data, items) + '.pdf'
            )
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    except Exception as e:
        import traceback
        return jsonify({'error': traceback.format_exc()}), 500

@app.route('/download/docx', methods=['POST'])
def download_docx():
    try:
        data  = request.get_json()
        items, items_total  = process_items(data.get('items', []))
        extras, extras_total = process_extras(data.get('extras', []))
        override = data.get('total_tagihan_override')
        grand_total = override if (override and override > 0) else (items_total + extras_total)
        doc = build_docx(data, items, extras, grand_total)

        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        docx_bytes = buf.read()

        return make_download_response(
            docx_bytes,
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            generate_filename(data, items) + '.docx'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# WSGI entry point for Vercel
application = app

if __name__ == '__main__':
    app.run(debug=False, port=5000, use_reloader=False)
