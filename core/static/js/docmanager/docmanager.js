document.addEventListener('DOMContentLoaded', function () {
    const searchInput = document.getElementById('searchInput');
    const programFilter = document.getElementById('programFilter');
    const cards = document.querySelectorAll('.document-grid .card');

    // Elemen untuk view switcher
    const gridViewBtn = document.getElementById('gridViewBtn');
    const listViewBtn = document.getElementById('listViewBtn');
    const documentGrid = document.querySelector('.document-grid');

    function filterAndSearch() {
        const searchTerm = searchInput.value.toLowerCase();
        const selectedProgram = programFilter.value;

        cards.forEach(card => {
            // Mengambil semua teks relevan dari dalam card untuk pencarian yang lebih baik
            const cardText = card.innerText.toLowerCase();
            const program = card.dataset.program;

            // Cek kondisi pencocokan
            const matchesSearch = cardText.includes(searchTerm);
            const matchesFilter = selectedProgram === "" || program === selectedProgram;

            // Tampilkan atau sembunyikan card berdasarkan kedua kondisi
            if (matchesSearch && matchesFilter) {
                card.style.display = ''; // Gunakan display default dari CSS
            } else {
                card.style.display = 'none';
            }
        });
    }

    // Pastikan semua elemen ada sebelum menambahkan event listener
    if (gridViewBtn && listViewBtn && documentGrid) {
        // Event listener untuk tombol Grid View
        gridViewBtn.addEventListener('click', () => {
            documentGrid.classList.remove('list-view');
            gridViewBtn.classList.add('active');
            listViewBtn.classList.remove('active');
        });

        // Event listener untuk tombol List View
        listViewBtn.addEventListener('click', () => {
            documentGrid.classList.add('list-view');
            listViewBtn.classList.add('active');
            gridViewBtn.classList.remove('active');
        });
    }

    // Tambahkan event listener untuk input pencarian dan dropdown filter
    if (searchInput) searchInput.addEventListener('keyup', filterAndSearch);
    if (programFilter) programFilter.addEventListener('change', filterAndSearch);
});
