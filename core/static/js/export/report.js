// static/js/export/report.js
(function () {
  // Pemetaan judul kartu -> kode report untuk backend
  const REPORT_MAP = {
    "laporan kegiatan": "kegiatan",
    "laporan anggaran": "anggaran",
    "laporan evaluasi": "evaluasi",
  };

  // Utilities
  const qs = (sel, el = document) => el.querySelector(sel);
  const qsa = (sel, el = document) => Array.from(el.querySelectorAll(sel));

  // Buat <dialog> sekali, disisipkan dinamis saat pertama dipakai
  function ensureDialog() {
    let dlg = qs("#exportPdfDialog");
    if (dlg) return dlg;

    dlg = document.createElement("dialog");
    dlg.id = "exportPdfDialog";
    dlg.style.padding = "0";
    dlg.innerHTML = `
      <form method="dialog" style="width: 560px; max-width: 95vw; border: 1px solid #e5e7eb; border-radius: 12px; overflow:hidden; font-family: system-ui, -apple-system, Segoe UI, Roboto, 'Helvetica Neue', Arial;">
        <div style="padding:16px 20px; background:#f8fafc; border-bottom:1px solid #e5e7eb; display:flex; align-items:center; gap:8px;">
          <ion-icon name="document-text-outline"></ion-icon>
          <strong id="dlgTitle">Ekspor PDF</strong>
        </div>

        <div style="padding:18px 20px; display:grid; gap:14px;">
          <div style="display:grid; gap:6px;">
            <label for="startDate">Rentang tanggal (mulai)</label>
            <input id="startDate" type="date" style="padding:10px; border:1px solid #d1d5db; border-radius:8px;" required>
          </div>

          <div style="display:grid; gap:6px;">
            <label for="endDate">Rentang tanggal (akhir)</label>
            <input id="endDate" type="date" style="padding:10px; border:1px solid #d1d5db; border-radius:8px;" required>
          </div>

          <div style="display:grid; gap:6px;">
            <label for="categorySelect">Filter kategori (opsional)</label>
            <select id="categorySelect" style="padding:10px; border:1px solid #d1d5db; border-radius:8px;">
              <option value="">Semua kategori</option>
            </select>
            <small style="color:#6b7280">Kosongkan bila ingin semua kategori.</small>
          </div>

          <div style="display:grid; gap:6px;">
            <label>Ringkasan yang akan ditampilkan</label>
            <ul style="margin:0; padding-left:18px; color:#374151; line-height:1.5;">
              <li>Ringkasan anggaran & outcome per kategori</li>
              <li>Grafik kecil (sparkline) tren bulanan*</li>
              <li>Tabel detail sesuai filter</li>
            </ul>
            <small style="color:#6b7280">* Elemen grafis dirender server-side pada template PDF.</small>
          </div>
        </div>

        <div style="display:flex; justify-content:flex-end; gap:10px; padding:14px 20px; border-top:1px solid #e5e7eb; background:#fafafa;">
          <button value="cancel" type="button" id="btnCancel" style="padding:10px 14px; border:1px solid #d1d5db; background:#fff; border-radius:8px;">Batal</button>
          <button id="btnSubmit" type="submit" style="padding:10px 14px; border:0; background:#111827; color:#fff; border-radius:8px;">Buat PDF</button>
        </div>
      </form>
    `;
    document.body.appendChild(dlg);

    // Tutup dialog jika klik "Batal" atau backdrop
    qs("#btnCancel", dlg).addEventListener("click", () => dlg.close());
    dlg.addEventListener("cancel", () => dlg.close());

    return dlg;
  }

  // Muat kategori dari backend (JSON)
  async function loadCategories(selectEl) {
    try {
      const res = await fetch("/app/export/categories/"); // URL sudah benar
      if (!res.ok) return;
      const data = await res.json(); // [{id, name}]
      // bersihkan dulu selain option pertama
      selectEl.querySelectorAll("option:not(:first-child)").forEach(o => o.remove());
      data.forEach(k => {
        const opt = document.createElement("option");
        opt.value = k.id;
        opt.textContent = k.name;
        selectEl.appendChild(opt);
      });
    } catch (e) {
      // diamkan – kategori opsional
      console.warn("Gagal memuat kategori:", e);
    }
  }

  // Ambil tipe report berdasarkan judul card
  function getReportTypeFromCard(cardEl) {
    const h3 = qs("h3", cardEl);
    if (!h3) return "kegiatan";
    const key = h3.textContent.trim().toLowerCase();
    for (const k in REPORT_MAP) {
      if (key.includes(k)) return REPORT_MAP[k];
    }
    return "kegiatan";
  }

  // Inisialisasi: pasang handler klik di semua tombol PDF
  function init() {
    const buttons = qsa(".report-card .export-buttons .export-btn.pdf");
    if (!buttons.length) return;

    const dlg = ensureDialog();
    const startEl = qs("#startDate", dlg);
    const endEl   = qs("#endDate", dlg);
    const catEl   = qs("#categorySelect", dlg);
    const titleEl = qs("#dlgTitle", dlg);

    // default tanggal: bulan ini
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    startEl.value = `${y}-${m}-01`;
    endEl.value = `${y}-${String(now.getDate()).padStart(2, "0")}`;

    loadCategories(catEl);

    let currentReport = "kegiatan";

    buttons.forEach(btn => {
      btn.addEventListener("click", (ev) => {
        const card = ev.currentTarget.closest(".report-card");
        currentReport = getReportTypeFromCard(card);
        titleEl.textContent = `Ekspor PDF – ${currentReport.charAt(0).toUpperCase() + currentReport.slice(1)}`;
        dlg.showModal();
      });
    });

    // Submit dialog => buka tab untuk unduh PDF
    dlg.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!startEl.value || !endEl.value) return;

      const params = new URLSearchParams({
        report: currentReport,
        start: startEl.value,
        end: endEl.value,
      });
      if (catEl.value) params.set("category", catEl.value);

      // Buka/unduh PDF
      const url = `/app/export/pdf/?${params.toString()}`; // URL sudah benar
      window.open(url, "_blank");
      dlg.close();
    });
  }

  // Tunggu DOM siap
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
