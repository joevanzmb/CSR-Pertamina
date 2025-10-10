document.addEventListener("DOMContentLoaded", function () {
    const searchInput = document.querySelector('.search-input');
    const filterStatus = document.querySelector('.filter-status');
    const filterProgram = document.querySelector('.filter-program');
    const kegiatanItems = document.querySelectorAll('.kegiatan-item');

    // Elemen untuk Split View Detail
    const kegiatanContainer = document.querySelector('.kegiatan-container');
    const detailPanel = document.getElementById('detailPanel');
    const detailContent = document.getElementById('detailContent');
    const closePanelBtn = document.getElementById('closePanelBtn');

    // Elemen untuk Modal Tambah Kegiatan
    const addKegiatanBtn = document.getElementById('addKegiatanBtn');
    const addKegiatanModal = document.getElementById('addKegiatanModal');
    const closeModal = document.getElementById('closeModal');


    searchInput.addEventListener('input', filterList);
    filterStatus.addEventListener('change', filterList);
    filterProgram.addEventListener('change', filterList);

    // Logika untuk mengubah warna hover berdasarkan status
    kegiatanItems.forEach(item => {
        const status = item.getAttribute('data-status');

        item.addEventListener('mouseenter', () => {
            if (status === 'selesai') {
                item.style.borderColor = '#b7e4c7'; // Greenish border
                item.style.backgroundColor = '#f8fff9'; // Light green background
            } else if (status === 'progress') {
                item.style.borderColor = '#f9e5b7'; // Yellowish border
                item.style.backgroundColor = '#fffaf0'; // Light yellow background
            } else if (status === 'pending') {
                item.style.borderColor = '#f5b7b7'; // Reddish border
                item.style.backgroundColor = '#fff5f5'; // Light red background
            }
        });

        item.addEventListener('mouseleave', () => {
            // Hapus style inline agar kembali ke style CSS asli
            item.style.borderColor = '';
            item.style.backgroundColor = '';
        });

        // Logika untuk membuka panel detail
        item.addEventListener('click', () => {
            // Hapus kelas aktif dari semua item lain terlebih dahulu
            kegiatanItems.forEach(el => {
                el.classList.remove('active-item');
            });
            // Tambahkan kelas aktif ke item yang diklik
            item.classList.add('active-item');

            // Ambil data dari item yang diklik
            const title = item.querySelector('.project-title')?.textContent || 'Judul tidak tersedia';
            const status = item.dataset.status;
            const statusBadgeHTML = item.querySelector('.status-badge')?.outerHTML || '';
            const metaHTML = item.querySelector('.kegiatan-meta')?.innerHTML || '';
            const desc = item.querySelector('.project-desc')?.textContent || 'Deskripsi tidak tersedia.';

            // Ambil konten dari elemen yang akan dipindahkan (hasil dan evaluasi)
            const hasilKegiatanEl = item.querySelector('.hasil-kegiatan');
            const evaluasiCsrEl = item.querySelector('.evaluasi-csr');

            // Buat konten HTML untuk panel detail
            let detailHTML = `
                <h2>${title}</h2>
                ${statusBadgeHTML}
                <div class="detail-section">
                    <h4>Deskripsi</h4>
                    <p>${desc}</p>
                </div>
                <div class="detail-section">
                    <h4>Detail Kegiatan</h4>
                    <p>${metaHTML.replace(/<span>/g, '<div>').replace(/<\/span>/g, '</div>')}</p>
                </div>
            `;

            // Tambahkan bagian 'Hasil Kegiatan' jika ada
            if (hasilKegiatanEl) {
                detailHTML += `<div class="detail-section"><div class="hasil-kegiatan status-${status}">${hasilKegiatanEl.innerHTML}</div></div>`;
            }
            // Tambahkan bagian 'Evaluasi' jika ada
            if (evaluasiCsrEl) {
                detailHTML += `<div class="detail-section"><div class="evaluasi-csr">${evaluasiCsrEl.innerHTML}</div></div>`;
            }

            detailContent.innerHTML = detailHTML;
            kegiatanContainer.classList.add('split-view-active');
        });
    });

    function filterList() {
        const searchTerm = searchInput.value.toLowerCase();
        const selectedStatus = filterStatus.value;
        const selectedProgram = filterProgram.value;

        kegiatanItems.forEach(item => {
            const title = item.querySelector('.project-title')?.textContent.toLowerCase() || '';
            const desc = item.querySelector('.project-desc')?.textContent.toLowerCase() || '';
            const status = item.getAttribute('data-status');
            const program = item.getAttribute('data-program');

            const matchesSearch = title.includes(searchTerm) || desc.includes(searchTerm);
            const matchesStatus = selectedStatus ? status === selectedStatus : true;
            const matchesProgram = selectedProgram ? program === selectedProgram : true;

            item.style.display = (matchesSearch && matchesStatus && matchesProgram) ? '' : 'none';
        });
    }

    // Logika untuk menutup panel detail
    if (closePanelBtn) {
        closePanelBtn.addEventListener('click', () => {
            kegiatanContainer.classList.remove('split-view-active');
            // Hapus juga kelas aktif dari item yang dipilih
            const activeItem = document.querySelector('.kegiatan-item.active-item');
            if (activeItem) {
                activeItem.classList.remove('active-item');
            }
        });
    }

    // --- Logika untuk Modal Tambah Kegiatan ---
    if (addKegiatanBtn && addKegiatanModal && closeModal) {
        // Buka modal saat tombol 'Tambah Kegiatan' diklik
        addKegiatanBtn.onclick = function() {
            addKegiatanModal.style.display = "block";
        }

        // Tutup modal saat tombol 'x' diklik
        closeModal.onclick = function() {
            addKegiatanModal.style.display = "none";
        }

        // Tutup modal jika pengguna mengklik di luar area modal
        window.onclick = function(event) {
            if (event.target == addKegiatanModal) {
                addKegiatanModal.style.display = "none";
            }
        }
    }

});
