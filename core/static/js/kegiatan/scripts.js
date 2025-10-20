document.addEventListener("DOMContentLoaded", function () {
    const searchInput = document.querySelector('.search-input');
    const filterStatus = document.querySelector('.filter-status');
    const filterProgram = document.querySelector('.filter-program');
    const kegiatanItems = document.querySelectorAll('.kegiatan-item');

    // Elemen untuk Split View Detail (pastikan ID ini ada di HTML Anda)
    const kegiatanContainer = document.querySelector('.kegiatan-container');
    const detailPanel = document.getElementById('detailPanel');
    const detailContent = document.getElementById('detailContent');
    const closePanelBtn = document.getElementById('closePanelBtn');

    // Elemen untuk Modal Tambah Kegiatan (pastikan ID ini ada di HTML Anda)
    const addKegiatanBtn = document.getElementById('addKegiatanBtn');
    const addKegiatanModal = document.getElementById('addKegiatanModal');
    const closeModal = document.getElementById('closeModal');

    // Elemen untuk Modal Edit Kegiatan
    const editKegiatanModal = document.getElementById('editKegiatanModal');
    const closeEditModal = document.getElementById('closeEditModal');
    const editKegiatanForm = document.getElementById('editKegiatanForm');

    // Variabel untuk menyimpan data kegiatan yang sedang aktif di panel detail
    let currentActiveData = null;


    searchInput.addEventListener('input', filterList);
    filterStatus.addEventListener('change', filterList);
    filterProgram.addEventListener('change', filterList);

    kegiatanItems.forEach(item => {
        const status = item.getAttribute('data-status');

        // Logika untuk mengubah warna hover berdasarkan status
        item.addEventListener('mouseenter', () => {
            if (status === 'completed') {
                item.style.borderColor = '#b7e4c7'; // Greenish border
                item.style.backgroundColor = '#f8fff9'; // Light green background
            } else if (status === 'in-progress') { // Menggunakan 'in-progress' sesuai data-status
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
        item.addEventListener('click', async () => {
            // Hapus kelas aktif dari semua item lain terlebih dahulu
            kegiatanItems.forEach(el => {
                el.classList.remove('active-item');
            });
            // Tambahkan kelas aktif ke item yang diklik
            item.classList.add('active-item');
            
            const pk = item.dataset.pk;
            try {
                const response = await fetch(`/app/kegiatan/${pk}/detail/`);
                if (!response.ok) throw new Error('Gagal mengambil data detail.');
                const data = await response.json();

                // Simpan data yang aktif saat ini
                currentActiveData = data;

                // Buat daftar dokumen
                let dokumenHTML = '';
                if (data.dokumen && data.dokumen.length > 0) {
                    dokumenHTML = data.dokumen.map(doc => 
                        `<li>
                            <a href="${doc.url}" target="_blank" class="detail-value">${doc.name}</a>
                            <span class="detail-label">Dokumen</span>
                        </li>`
                    ).join('');
                } else {
                    dokumenHTML = '<li><span class="detail-label">Tidak ada dokumen terlampir.</span></li>';
                }

                // Buat galeri gambar dengan slider
                let galleryHTML = '';
                if (data.gallery && data.gallery.length > 0) {
                    if (data.gallery.length > 1) {
                        // Buat slider jika lebih dari 1 gambar
                        const slides = data.gallery.map((img, index) => `
                            <div class="slide ${index === 0 ? 'active' : ''}">
                                <img src="${img.url}" alt="${data.nama_kegiatan}">
                            </div>
                        `).join('');
                        galleryHTML = `
                            <div class="detail-image-container gallery-slider">
                                ${slides}
                                <a class="prev" onclick="plusSlides(-1)">&#10094;</a>
                                <a class="next" onclick="plusSlides(1)">&#10095;</a>
                            </div>`;
                    } else {
                        // Tampilkan satu gambar jika hanya ada 1
                        galleryHTML = `
                            <div class="detail-image-container">
                                <img src="${data.gallery[0].url}" alt="${data.nama_kegiatan}">
                            </div>`;
                    }
                } else {
                    galleryHTML = ''; // Tidak ada gambar
                }

                // Buat konten HTML untuk panel detail
                const detailHTML = `
                    ${galleryHTML}

                    <h2>${data.nama_kegiatan}</h2>
                    <span class="status-badge ${data.status_class}">${data.status_display}</span>
                    
                    <div class="detail-section">
                        <h4>Deskripsi</h4>
                        <p>${data.deskripsi}</p>
                    </div>

                    ${data.evaluasi ? `
                        <div class="detail-section evaluation-result-box">
                            <h4>Hasil Evaluasi CSR</h4>
                            <div class="evaluation-content">
                                <div class="evaluation-score">
                                    <div class="stars">
                                        ${'★'.repeat(data.evaluasi.skor)}${'☆'.repeat(5 - data.evaluasi.skor)}
                                    </div>
                                    <span>${data.evaluasi.skor} dari 5 Bintang</span>
                                </div>
                                <p class="evaluation-notes">"${data.evaluasi.catatan || 'Tidak ada catatan.'}"</p>
                            </div>
                        </div>
                    ` : ''}

                    <div class="detail-section">
                        <h4>Detail Kegiatan</h4>
                        <ul class="detail-list">
                            <li><span class="detail-label">Tanggal</span><span class="detail-value">${data.tanggal}</span></li>
                            <li><span class="detail-label">Lokasi</span><span class="detail-value">${data.lokasi}</span></li>
                            <li><span class="detail-label">Program</span><span class="detail-value">${data.kategori}</span></li>
                            <li><span class="detail-label">Anggaran</span><span class="detail-value">${data.anggaran}</span></li>
                        </ul>
                    </div>

                    <div class="detail-section">
                        <h4>Dokumen Terkait</h4>
                        <ul class="detail-list">${dokumenHTML}</ul>
                    </div>

                    <div class="detail-actions">
                        <button data-pk="${data.pk}" class="action-btn edit-btn-trigger">
                            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L10.582 16.07a4.5 4.5 0 0 1-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 0 1 1.13-1.897l8.932-8.931Zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0 1 15.75 21H5.25A2.25 2.25 0 0 1 3 18.75V8.25A2.25 2.25 0 0 1 5.25 6H10" /></svg>
                            Edit
                        </button>
                        <form action="/app/kegiatan/${data.pk}/delete/" method="POST" onsubmit="return confirm('Apakah Anda yakin ingin menghapus kegiatan ini?');">
                            <input type="hidden" name="csrfmiddlewaretoken" value="${document.querySelector('[name=csrfmiddlewaretoken]').value}">
                            <button type="submit" class="action-btn delete-btn">
                                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0" /></svg>
                                Hapus
                            </button>
                        </form>
                    </div>
                `;

                detailContent.innerHTML = detailHTML;
                kegiatanContainer.classList.add('split-view-active');

                // Inisialisasi slider jika ada
                if (data.gallery && data.gallery.length > 1) {
                    slideIndex = 1;
                    showSlides(slideIndex);
                }


            } catch (error) {
                console.error('Error fetching details:', error);
                detailContent.innerHTML = `<p class="detail-placeholder">Gagal memuat detail kegiatan.</p>`;
            }
        });
    });

    // --- Event Delegation untuk Tombol Aksi di Panel Detail ---
    // Listener ini dipasang di parent (detailContent) dan akan menangani klik
    // pada tombol edit yang dibuat secara dinamis.
    detailContent.addEventListener('click', async function(event) {
        // Cek apakah yang diklik adalah tombol edit
        if (event.target.closest('.edit-btn-trigger')) {
            // Gunakan data yang sudah disimpan di currentActiveData
            if (currentActiveData) {
                openEditModal(currentActiveData);
            } else {
                alert('Data kegiatan tidak ditemukan. Coba pilih kembali kegiatan.');
            }
        }
    });

    // --- Logika untuk Modal Edit Kegiatan ---
    if (editKegiatanModal && closeEditModal) {
        // Tutup modal saat tombol 'x' diklik
        closeEditModal.onclick = function() {
            editKegiatanModal.style.display = "none";
        }
    }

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

    // Logika untuk menutup panel detail (pastikan tombol close ada di HTML)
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

    function openEditModal(data) {
        // Fungsi untuk format tanggal dari "DD Mmm YYYY" ke "YYYY-MM-DD"
        function formatTanggalToInput(tanggalStr) {
            const date = new Date(tanggalStr);
            if (isNaN(date)) return '';
            const year = date.getFullYear();
            const month = String(date.getMonth() + 1).padStart(2, '0');
            const day = String(date.getDate()).padStart(2, '0');
            return `${year}-${month}-${day}`;
        }

        // Isi form di modal edit
        document.getElementById('edit-nama-kegiatan').value = data.nama_kegiatan;
        document.getElementById('edit-tanggal').value = formatTanggalToInput(data.tanggal);
        document.getElementById('edit-lokasi').value = data.lokasi; 
        document.getElementById('edit-kategori').value = data.kategori_value; // Menggunakan nilai asli dari model (e.g., 'pendidikan')
        document.getElementById('edit-deskripsi').value = data.deskripsi;
        document.getElementById('edit-anggaran').value = data.anggaran.replace(/[^0-9]/g, '');
        document.getElementById('edit-status').value = data.status_class;

        // Tampilkan daftar gambar yang ada dengan opsi hapus dan set sebagai utama
        const galleryListContainer = document.getElementById('gallery-edit-list');
        galleryListContainer.innerHTML = ''; // Kosongkan list sebelumnya
        if (data.gallery && data.gallery.length > 0) {
            data.gallery.forEach(img => {
                const item = document.createElement('div');
                item.className = 'dokumen-item'; // Menggunakan style yang sama dengan item dokumen untuk konsistensi
                item.dataset.imgId = img.id;
                item.innerHTML = `
                    <span class="dokumen-name">${img.name}</span>
                    <div class="gallery-item-controls">
                        <label class="set-utama-label">
                            <input type="radio" name="set_gambar_utama" value="${img.id}" ${img.is_utama ? 'checked' : ''}> Utama
                        </label>
                        <span class="delete-dokumen-btn" title="Hapus gambar ini">&times;</span>
                    </div>
                `;

                // Event listener untuk tombol hapus
                item.querySelector('.delete-dokumen-btn').onclick = function() {
                    // Buat input hidden untuk menandai penghapusan
                    const hiddenInput = document.createElement('input');
                    hiddenInput.type = 'hidden';
                    hiddenInput.name = 'hapus_gambar';
                    hiddenInput.value = img.id;
                    editKegiatanForm.appendChild(hiddenInput);
                    // Hapus item dari tampilan
                    item.remove();
                };
                galleryListContainer.appendChild(item);
            });
        } else {
            galleryListContainer.innerHTML = '<span class="no-dokumen-placeholder">Tidak ada gambar terlampir.</span>';
        }

        // Tampilkan daftar dokumen yang ada dengan opsi hapus
        const dokumenListContainer = document.getElementById('dokumen-edit-list');
        dokumenListContainer.innerHTML = ''; // Kosongkan list sebelumnya
        if (data.dokumen && data.dokumen.length > 0) {
            data.dokumen.forEach(doc => {
                const docItem = document.createElement('div');
                docItem.className = 'dokumen-item';
                docItem.dataset.docId = doc.id;
                
                const docName = document.createElement('span');
                docName.textContent = doc.name;
                docItem.appendChild(docName);

                const deleteBtn = document.createElement('span');
                deleteBtn.className = 'delete-dokumen-btn';
                deleteBtn.innerHTML = '&times;';
                deleteBtn.title = 'Hapus dokumen ini';
                deleteBtn.onclick = function() {
                    // Buat input hidden untuk menandai penghapusan
                    const hiddenInput = document.createElement('input');
                    hiddenInput.type = 'hidden';
                    hiddenInput.name = 'hapus_dokumen';
                    hiddenInput.value = doc.id;
                    editKegiatanForm.appendChild(hiddenInput);
                    // Hapus item dari tampilan
                    docItem.remove();
                };
                docItem.appendChild(deleteBtn);
                dokumenListContainer.appendChild(docItem);
            });
        }
        else {
            dokumenListContainer.innerHTML = '<span class="no-dokumen-placeholder">Tidak ada dokumen terlampir.</span>';
        }



        // Atur action form dan tampilkan modal
        editKegiatanForm.action = `/app/kegiatan/${data.pk}/edit/`;
        editKegiatanModal.style.display = 'block';
    }

    // --- Logika untuk Modal Tambah Kegiatan --- (pastikan elemen modal ada di HTML)
    if (addKegiatanBtn && addKegiatanModal && closeModal) {
        // Buka modal saat tombol 'Tambah Kegiatan' diklik
        addKegiatanBtn.onclick = function() {
            addKegiatanModal.style.display = "block";
        }

        // Tutup modal saat tombol 'x' diklik
        closeModal.onclick = function() {
            addKegiatanModal.style.display = "none";
        }
    }

    // Event listener global untuk menutup modal saat klik di luar area konten
    window.addEventListener('click', function(event) {
        if (event.target == addKegiatanModal) {
            addKegiatanModal.style.display = "none";
        }
        if (event.target == editKegiatanModal) {
            editKegiatanModal.style.display = "none";
        }
    });
});

// --- Fungsi untuk Slider Galeri ---
let slideIndex = 1;

function plusSlides(n) {
    showSlides(slideIndex += n);
}

function showSlides(n) {
    let i;
    let slides = document.getElementsByClassName("slide");
    if (slides.length === 0) return;

    if (n > slides.length) {slideIndex = 1}
    if (n < 1) {slideIndex = slides.length}

    for (i = 0; i < slides.length; i++) {
        slides[i].style.display = "none";
    }

    slides[slideIndex-1].style.display = "block";
}
