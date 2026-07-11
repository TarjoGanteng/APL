let itemCount = 0;
let extraCount = 0;

// ---- FORMAT RUPIAH ----
function formatRupiah(value) {
  let num = String(value).replace(/\D/g, '');
  if (!num) return '';
  return num.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

// ---- RUPIAH INPUT HANDLER ----
function attachRupiahFormat(input) {
  input.addEventListener('input', function () {
    const raw = this.value.replace(/\./g, '');
    this.value = formatRupiah(raw);
  });
}

// ---- HITUNG JUMLAH HARI ----
function hitungHari(mulai, selesai) {
  if (!mulai || !selesai) return 1;
  const d1 = new Date(mulai);
  const d2 = new Date(selesai);
  const diff = Math.round((d2 - d1) / (1000 * 60 * 60 * 24));
  return diff <= 0 ? 1 : diff + 1;
}

// ---- RECALC SUBTOTAL PER ITEM ----
function recalcItem(row) {
  const harga = parseFloat(row.querySelector('.item-harga').value.replace(/\./g, '')) || 0;
  const qty   = parseInt(row.querySelector('.item-qty').value) || 1;
  const mulai   = row.querySelector('.item-tanggal-mulai').value;
  const selesai = row.querySelector('.item-tanggal-selesai').value;
  const hari  = hitungHari(mulai, selesai);
  const subtotal = harga * qty * hari;
  const badge = row.querySelector('.item-subtotal-badge');
  if (badge) badge.textContent = subtotal > 0 ? 'Subtotal: Rp ' + formatRupiah(subtotal) : '';
  recalcTotalTagihan();
}

// ---- RECALC TOTAL TAGIHAN (auto, editable) ----
function recalcTotalTagihan() {
  let total = 0;

  // hitung dari item kendaraan
  document.querySelectorAll('.item-row').forEach(row => {
    const harga   = parseFloat(row.querySelector('.item-harga').value.replace(/\./g, '')) || 0;
    const qty     = parseInt(row.querySelector('.item-qty').value) || 1;
    const mulai   = row.querySelector('.item-tanggal-mulai').value;
    const selesai = row.querySelector('.item-tanggal-selesai').value;
    const hari    = hitungHari(mulai, selesai);
    total += harga * qty * hari;
  });

  // hitung dari biaya lainnya
  document.querySelectorAll('.extra-row').forEach(row => {
    const nominal = parseFloat(row.querySelector('.extra-nominal').value.replace(/\./g, '')) || 0;
    total += nominal;
  });

  const input = document.getElementById('total_tagihan');
  if (input) input.value = formatRupiah(total);
}

// ---- ADD ITEM ROW ----
function addItem() {
  itemCount++;
  const template = document.getElementById('item-template');
  const clone = template.content.cloneNode(true);

  const row = clone.querySelector('.item-row');
  row.dataset.index = itemCount;
  row.querySelector('.item-number').textContent = `Kendaraan #${itemCount}`;

  // Set today as default date for both fields
  const today = new Date().toISOString().split('T')[0];
  row.querySelector('.item-tanggal-mulai').value = today;
  row.querySelector('.item-tanggal-selesai').value = today;

  // Attach rupiah format
  const hargaInput = row.querySelector('.item-harga');
  attachRupiahFormat(hargaInput);
  hargaInput.addEventListener('input', () => recalcItem(row));

  // Attach date change listeners
  row.querySelector('.item-tanggal-mulai').addEventListener('change', () => recalcItem(row));
  row.querySelector('.item-tanggal-selesai').addEventListener('change', () => recalcItem(row));
  row.querySelector('.item-qty').addEventListener('input', () => recalcItem(row));

  document.getElementById('items-container').appendChild(clone);
  recalcTotalTagihan();
}

// ---- ADD EXTRA ROW (Lainnya) ----
function addExtra() {
  extraCount++;
  const template = document.getElementById('extra-template');
  const clone = template.content.cloneNode(true);

  const row = clone.querySelector('.extra-row');
  row.dataset.index = extraCount;
  row.querySelector('.extra-number').textContent = `Lainnya #${extraCount}`;

  const nominalInput = row.querySelector('.extra-nominal');
  attachRupiahFormat(nominalInput);
  nominalInput.addEventListener('input', () => recalcTotalTagihan());

  document.getElementById('extras-container').appendChild(clone);
  recalcTotalTagihan();
}

// ---- REMOVE ITEM ROW ----
function removeItem(btn) {
  const row = btn.closest('.item-row');
  row.style.animation = 'slideIn 0.15s ease reverse';
  setTimeout(() => { row.remove(); recalcTotalTagihan(); }, 140);
}

// ---- REMOVE EXTRA ROW ----
function removeExtra(btn) {
  const row = btn.closest('.extra-row');
  row.style.animation = 'slideIn 0.15s ease reverse';
  setTimeout(() => { row.remove(); recalcTotalTagihan(); }, 140);
}

// ---- COLLECT FORM DATA ----
function collectData() {
  const items = [];
  document.querySelectorAll('.item-row').forEach(row => {
    items.push({
      kendaraan      : row.querySelector('.item-kendaraan').value.trim(),
      tanggal_mulai  : row.querySelector('.item-tanggal-mulai').value,
      tanggal_selesai: row.querySelector('.item-tanggal-selesai').value,
      driver         : row.querySelector('.item-driver').value.trim(),
      qty            : row.querySelector('.item-qty').value || 1,
      harga          : row.querySelector('.item-harga').value.replace(/\./g, '') || 0,
    });
  });

  const extras = [];
  document.querySelectorAll('.extra-row').forEach(row => {
    extras.push({
      label  : row.querySelector('.extra-label').value.trim(),
      nominal: row.querySelector('.extra-nominal').value.replace(/\./g, '') || 0,
    });
  });

  const totalTagihanRaw = document.getElementById('total_tagihan');
  const total_tagihan_override = totalTagihanRaw
    ? parseFloat(totalTagihanRaw.value.replace(/\./g, '')) || null
    : null;

  return {
    tanggal: document.getElementById('tanggal').value,
    nama_penyewa: document.getElementById('nama_penyewa').value.trim(),
    alamat_penyewa: document.getElementById('alamat_penyewa').value.trim(),
    telp_penyewa: document.getElementById('telp_penyewa').value.trim(),
    keterangan: document.getElementById('keterangan').value.trim(),
    items: items,
    extras: extras,
    total_tagihan_override: total_tagihan_override,
  };
}

// ---- FORMAT DATE ----
function formatTanggal(dateStr) {
  if (!dateStr) return '';
  const months = ['Januari','Februari','Maret','April','Mei','Juni',
                  'Juli','Agustus','September','Oktober','November','Desember'];
  const [y, m, d] = dateStr.split('-');
  return `${parseInt(d)} ${months[parseInt(m) - 1]} ${y}`;
}

// ---- PREVIEW ----
async function updatePreview() {
  const data = collectData();
  if (!data.nama_penyewa && data.items.length === 0) {
    showToast('Isi form terlebih dahulu!', 'error');
    return;
  }

  try {
    const resp = await fetch('/preview', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    const result = await resp.json();
    renderPreview(result);
    // Auto-close sidebar on mobile after preview
    if (window.innerWidth <= 768) closeSidebar();
  } catch (e) {
    showToast('Gagal memuat preview: ' + e.message, 'error');
  }
}

// ---- RENDER PREVIEW ----
function renderPreview(data) {
  const paper = document.getElementById('invoice-preview');

  const itemRows = (data.items || []).map(item => `
    <tr>
      <td>${item.kendaraan || '-'}</td>
      <td>${item.tanggal_sewa || '-'}</td>
      <td>${item.driver || '-'}</td>
      <td>${item.qty || 1}</td>
      <td class="td-harga">${item.harga || 'Rp 0'}</td>
      <td>${item.total || 'Rp 0'}</td>
    </tr>
  `).join('');

  const extraRows = (data.extras || []).filter(e => e.nominal && e.nominal !== 'Rp 0').map(ex => `
    <tr class="extra-summary-row">
      <td colspan="4" style="text-align:right;color:#555;font-style:italic;">${ex.label || 'Lainnya'}</td>
      <td class="td-harga" style="color:#555;">—</td>
      <td style="font-weight:600;">${ex.nominal}</td>
    </tr>
  `).join('');

  const keteranganBlock = data.keterangan ? `
    <div class="footer-section-title">Keterangan</div>
    <div class="keterangan-text">${data.keterangan}</div>
    <br>
  ` : '';

  const alamatPenyewa = [
    data.alamat_penyewa,
    data.telp_penyewa ? `Telp: ${data.telp_penyewa}` : ''
  ].filter(Boolean).join('<br>');

  paper.innerHTML = `
    <!-- HEADER -->
    <div class="inv-header">
      <div class="inv-logo">
        <img src="/static/images/logoperusahaan.png" alt="Logo">
      </div>
      <div class="inv-date-box">
        <div class="inv-date-label">Tanggal Invoice</div>
        <div class="inv-date-value">${data.tanggal}</div>
        <div class="inv-title-badge">INVOICE</div>
      </div>
    </div>

    <!-- COMPANY + BILL TO -->
    <div class="inv-info-row">
      <div class="inv-company">
        <div class="company-name">ANGGA TRANSPORT</div>
        <div class="company-detail">
          Jl. Sidokabul Gg. Abimanyu, Sorosutan,<br>
          Kec. Umbulharjo, Kota Yogyakarta,<br>
          Daerah Istimewa Yogyakarta 55162<br>
          Telp: 0822-2598-8878<br>
          Email: Sumarno.17051974@gmail.com
        </div>
      </div>
      <div class="inv-bill-to">
        <div class="bill-to-label">Tagihan Untuk</div>
        <div class="bill-to-name">${data.nama_penyewa || '—'}</div>
        <div class="bill-to-detail">${alamatPenyewa}</div>
      </div>
    </div>

    <!-- TABLE -->
    <table class="inv-table">
      <thead>
        <tr>
          <th style="width:22%">Kendaraan</th>
          <th style="width:16%">Tanggal Sewa</th>
          <th style="width:18%">Driver</th>
          <th style="width:7%">Qty</th>
          <th style="width:17%">Harga / Unit</th>
          <th style="width:20%">Total</th>
        </tr>
      </thead>
      <tbody>
        ${itemRows || '<tr><td colspan="6" style="text-align:center;color:#aaa;padding:20px;">Belum ada item</td></tr>'}
        ${extraRows}
      </tbody>
    </table>

    <!-- GRAND TOTAL -->
    <div class="inv-total-row">
      <div class="total-box">
        <span class="total-label">Total Tagihan</span>
        <span class="total-value">${data.grand_total || 'Rp 0'}</span>
      </div>
    </div>

    <div class="inv-divider"></div>

    <!-- FOOTER -->
    <div class="inv-footer-row">
      <div class="inv-footer-left">
        ${keteranganBlock}
        <div class="footer-section-title">Informasi Pembayaran</div>
        <div class="bank-item bank-bca">
          <div class="bank-icon">🏦</div>
          <div class="bank-info">
            <div class="bank-name">Bank BCA</div>
            <div class="bank-norek">4451274966</div>
            <div class="bank-atasnama">a.n. Sumarno</div>
          </div>
        </div>
        <div class="bank-item bank-mandiri">
          <div class="bank-icon">🏛️</div>
          <div class="bank-info">
            <div class="bank-name">Bank Mandiri</div>
            <div class="bank-norek">1370023363290</div>
            <div class="bank-atasnama">a.n. Sumarno</div>
          </div>
        </div>
      </div>
      <div class="inv-footer-right">
        <div class="footer-section-title">Hormat Kami</div>
        <div class="ttd-area">
          <div class="ttd-label">ANGGA TRANSPORT</div>
          <img class="ttd-img" src="/static/images/ttdperusahaan.png" alt="TTD">
          <div class="ttd-name">Sumarno</div>
          <div class="ttd-jabatan">Pemilik / Owner</div>
        </div>
      </div>
    </div>
  `;
}

// ---- SYNC TOTAL TAGIHAN (user edited manually) ----
function syncTotalTagihan(input) {
  // Format rupiah saat user mengetik
  const raw = input.value.replace(/\./g, '');
  const num = raw.replace(/\D/g, '');
  input.value = num ? formatRupiah(num) : '';
}

// ---- PENDING SAVE DATA ----
let pendingSaveData = null;

// ---- DOWNLOAD PDF ----
async function downloadPDF() {
  const data = collectData();
  showToast('Membuat PDF...');
  try {
    const resp = await fetch('/download/pdf', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!resp.ok) {
      const err = await resp.json();
      showToast('Error: ' + err.error, 'error');
      return;
    }
    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'Invoice_ANGGA_TRANSPORT.pdf';
    a.click();
    URL.revokeObjectURL(url);
    showToast('\u2705 PDF berhasil didownload!');
    showSaveModal(data);
  } catch (e) {
    showToast('Gagal download PDF: ' + e.message, 'error');
  }
}

// ---- DOWNLOAD DOCX ----
async function downloadDOCX() {
  const data = collectData();
  showToast('Membuat DOCX...');
  try {
    const resp = await fetch('/download/docx', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!resp.ok) {
      const err = await resp.json();
      showToast('Error: ' + err.error, 'error');
      return;
    }
    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'Invoice_ANGGA_TRANSPORT.docx';
    a.click();
    URL.revokeObjectURL(url);
    showToast('\u2705 DOCX berhasil didownload!');
    showSaveModal(data);
  } catch (e) {
    showToast('Gagal download DOCX: ' + e.message, 'error');
  }
}

// =========================================================
// ---- SAVE MODAL ----
// =========================================================
function showSaveModal(data) {
  pendingSaveData = data;
  document.getElementById('save-modal').classList.add('active');
}

function closeSaveModal() {
  document.getElementById('save-modal').classList.remove('active');
  pendingSaveData = null;
}

function handleSaveOverlayClick(e) {
  if (e.target === document.getElementById('save-modal')) closeSaveModal();
}

async function confirmSave() {
  if (!pendingSaveData) return;
  try {
    await fetch('/history/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(pendingSaveData)
    });
    showToast('\u2705 Tersimpan ke riwayat!');
  } catch(e) {
    showToast('Gagal menyimpan: ' + e.message, 'error');
  }
  closeSaveModal();
}

// =========================================================
// ---- HISTORY MODAL ----
// =========================================================
async function showHistoryModal() {
  document.getElementById('history-modal').classList.add('active');
  const searchInput = document.getElementById('history-search');
  if (searchInput) { searchInput.value = ''; }
  await loadHistory();
}

function closeHistoryModal() {
  document.getElementById('history-modal').classList.remove('active');
}

function handleHistoryOverlayClick(e) {
  if (e.target === document.getElementById('history-modal')) closeHistoryModal();
}

async function loadHistory() {
  const container = document.getElementById('history-list');
  container.innerHTML = '<div class="history-loading">\u23F3 Memuat riwayat...</div>';
  try {
    const resp = await fetch('/history');
    const list = await resp.json();
    // Simpan ke variabel global agar bisa di-filter
    window._historyData = list;
    renderHistoryList(list);
  } catch(e) {
    container.innerHTML = '<div class="history-empty">Gagal memuat riwayat.</div>';
  }
}

// ---- FILTER HISTORY ----
function filterHistory(query) {
  const list = window._historyData || [];
  const q = query.trim().toLowerCase();
  if (!q) {
    renderHistoryList(list);
    return;
  }
  const filtered = list.filter(item =>
    (item.nama_penyewa || '').toLowerCase().includes(q) ||
    (item.kendaraan_list || '').toLowerCase().includes(q)
  );
  renderHistoryList(filtered, q);
}

// ---- RENDER HISTORY LIST ----
function renderHistoryList(list, query = '') {
  const container = document.getElementById('history-list');
  if (!list.length) {
    container.innerHTML = query
      ? `<div class="history-empty">🔍 Tidak ditemukan untuk "${query}"</div>`
      : '<div class="history-empty">📂 Belum ada riwayat invoice tersimpan.</div>';
    return;
  }

  function highlight(text, q) {
    if (!q || !text) return text || '';
    const escaped = q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    return text.replace(new RegExp(`(${escaped})`, 'gi'), '<mark>$1</mark>');
  }

  container.innerHTML = list.map(item => `
    <div class="history-item" onclick="fillFromHistory(${item.id})">
      <div class="history-item-info">
        <div class="history-item-name">${highlight(item.nama_penyewa || '\u2014', query)}</div>
        <div class="history-item-kend">${highlight(item.kendaraan_list || 'Tidak ada kendaraan', query)}</div>
        <div class="history-item-date">\uD83D\uDCC5 ${item.created_at}</div>
      </div>
      <button class="history-delete-btn" title="Hapus" onclick="event.stopPropagation(); deleteHistoryItem(${item.id})">\uD83D\uDDD1\uFE0F</button>
    </div>
  `).join('');
}

async function fillFromHistory(id) {
  try {
    const resp = await fetch(`/history/${id}`);
    const data = await resp.json();
    fillFormData(data);
    closeHistoryModal();
    showToast('\u2705 Data invoice berhasil dimuat!');
  } catch(e) {
    showToast('Gagal memuat data: ' + e.message, 'error');
  }
}

async function deleteHistoryItem(id) {
  if (!confirm('Hapus riwayat invoice ini?')) return;
  await fetch(`/history/${id}`, { method: 'DELETE' });
  showToast('\uD83D\uDDD1\uFE0F Riwayat dihapus');
  await loadHistory();
}

async function clearAllHistory() {
  if (!confirm('Hapus SEMUA riwayat invoice? Tindakan ini tidak bisa dibatalkan.')) return;
  await fetch('/history/all', { method: 'DELETE' });
  showToast('\uD83D\uDDD1\uFE0F Semua riwayat dihapus');
  await loadHistory();
}

// ---- FILL FORM FROM HISTORY DATA ----
function fillFormData(data) {
  // Info penyewa
  document.getElementById('nama_penyewa').value    = data.nama_penyewa    || '';
  document.getElementById('alamat_penyewa').value  = data.alamat_penyewa  || '';
  document.getElementById('telp_penyewa').value    = data.telp_penyewa    || '';
  document.getElementById('keterangan').value      = data.keterangan      || '';

  // Reset & isi kendaraan
  document.getElementById('items-container').innerHTML = '';
  itemCount = 0;
  (data.items || []).forEach(item => {
    addItem();
    const rows = document.querySelectorAll('.item-row');
    const row  = rows[rows.length - 1];
    row.querySelector('.item-kendaraan').value       = item.kendaraan || '';
    row.querySelector('.item-tanggal-mulai').value   = item.tanggal_mulai || '';
    row.querySelector('.item-tanggal-selesai').value = item.tanggal_selesai || '';
    row.querySelector('.item-driver').value          = item.driver || '';
    row.querySelector('.item-qty').value             = item.qty || 1;
    const hRaw = String(item.harga || '').replace(/\D/g,'');
    row.querySelector('.item-harga').value = hRaw ? formatRupiah(hRaw) : '';
    recalcItem(row);
  });

  // Reset & isi extras
  document.getElementById('extras-container').innerHTML = '';
  extraCount = 0;
  (data.extras || []).forEach(ex => {
    addExtra();
    const rows = document.querySelectorAll('.extra-row');
    const row  = rows[rows.length - 1];
    row.querySelector('.extra-label').value   = ex.label || '';
    const nRaw = String(ex.nominal || '').replace(/\D/g,'');
    row.querySelector('.extra-nominal').value = nRaw ? formatRupiah(nRaw) : '';
  });

  // Total tagihan
  if (data.total_tagihan_override && data.total_tagihan_override > 0) {
    document.getElementById('total_tagihan').value = formatRupiah(String(data.total_tagihan_override));
  } else {
    recalcTotalTagihan();
  }
}

// ---- TOAST ----
function showToast(msg, type = 'info') {
  const existing = document.querySelector('.toast');
  if (existing) existing.remove();
  const toast = document.createElement('div');
  toast.className = `toast${type === 'error' ? ' error' : ''}`;
  toast.textContent = msg;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3000);
}

// ---- MOBILE SIDEBAR OPEN/CLOSE ----
function openSidebar() {
  const sidebar  = document.getElementById('sidebar');
  const backdrop = document.getElementById('sidebarBackdrop');
  sidebar.classList.add('is-open');
  backdrop.style.display = 'block';
  backdrop.style.opacity = '0';
  // force reflow untuk animasi
  backdrop.offsetHeight;
  backdrop.style.opacity = '1';
  backdrop.style.pointerEvents = 'auto';
  document.body.style.overflow = 'hidden';
}

function closeSidebar() {
  const sidebar  = document.getElementById('sidebar');
  const backdrop = document.getElementById('sidebarBackdrop');
  sidebar.classList.remove('is-open');
  backdrop.style.opacity = '0';
  backdrop.style.pointerEvents = 'none';
  setTimeout(() => { backdrop.style.display = 'none'; }, 300);
  document.body.style.overflow = '';
}

// ---- RESPONSIVE: tampilkan/sembunyikan elemen mobile ----
function applyResponsiveLayout() {
  const isMobile = window.innerWidth <= 768;
  const toggleBtn   = document.getElementById('btnToggleForm');
  const closeBtn    = document.getElementById('sidebarCloseBtn');
  const backdrop    = document.getElementById('sidebarBackdrop');
  const sidebar     = document.getElementById('sidebar');

  if (isMobile) {
    // Tampilkan toggle button
    if (toggleBtn) {
      toggleBtn.style.display = 'flex';
    }
    // Tampilkan close button di sidebar
    if (closeBtn) {
      closeBtn.style.display = 'flex';
    }
    // Aktifkan backdrop (tapi tetap tersembunyi sampai sidebar dibuka)
    if (backdrop && backdrop.style.display !== 'block') {
      backdrop.style.display = 'none';
    }
  } else {
    // Desktop: sembunyikan toggle & close button
    if (toggleBtn) {
      toggleBtn.style.display = 'none';
    }
    if (closeBtn) {
      closeBtn.style.display = 'none';
    }
    // Pastikan sidebar selalu terlihat di desktop
    if (sidebar) {
      sidebar.classList.remove('is-open');
    }
    // Sembunyikan backdrop
    if (backdrop) {
      backdrop.style.display = 'none';
      backdrop.style.opacity = '0';
    }
    document.body.style.overflow = '';
  }
}

// Close sidebar on Escape key
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeSidebar();
});

// ---- INIT ----
document.addEventListener('DOMContentLoaded', () => {
  addItem(); // Tambah 1 item default

  // Terapkan layout responsif saat halaman dimuat
  applyResponsiveLayout();

  // Pantau perubahan ukuran layar (termasuk DevTools mobile simulator)
  window.addEventListener('resize', applyResponsiveLayout);
});
