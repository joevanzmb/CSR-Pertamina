document.addEventListener('DOMContentLoaded', function () {
    const searchInput = document.getElementById('searchInput');
    const programFilter = document.getElementById('programFilter');
    const yearFilter = document.getElementById('yearFilter');
    const documentGrid = document.getElementById('document-grid');

    // Elemen untuk view switcher
    const gridBtn = document.getElementById('grid-view-btn');
    const listBtn = document.getElementById('list-view-btn');

    // Elemen untuk modal tambah dokumen
    const addDocBtn = document.getElementById('addDocBtn');
    const addDocModal = document.getElementById('addDocModal');
    const closeDocModal = document.getElementById('closeDocModal');

    // Fungsi untuk memfilter dokumen
    function filterDocuments() {
        const searchTerm = searchInput.value.toLowerCase();
        const selectedProgram = programFilter.value;
        const selectedYear = yearFilter.value;
        const cards = document.querySelectorAll('.document-grid .card');

        cards.forEach(card => {
            const fileName = card.querySelector('h3').textContent.toLowerCase();
            const programName = card.dataset.programName.toLowerCase();
            const fileYear = card.dataset.year || '';

            const matchesSearch = fileName.includes(searchTerm) || programName.includes(searchTerm);
            const matchesProgram = (selectedProgram === "" || !selectedProgram) ? true : programName === selectedProgram.toLowerCase();
            const matchesYear = (selectedYear === "" || !selectedYear) ? true : fileYear === selectedYear;

            if (matchesSearch && matchesProgram && matchesYear) {
                card.style.display = '';
            } else {
                card.style.display = 'none';
            }
        });
    }

    if (gridBtn && listBtn && documentGrid) {
        gridBtn.addEventListener('click', function () {
            documentGrid.classList.remove('list-view');
            gridBtn.classList.add('active');
            listBtn.classList.remove('active');
        });

        listBtn.addEventListener('click', function () {
            documentGrid.classList.add('list-view');
            listBtn.classList.add('active');
            gridBtn.classList.remove('active');
        });
    }

    if (searchInput) searchInput.addEventListener('input', filterDocuments);
    if (programFilter) programFilter.addEventListener('change', filterDocuments);
    if (yearFilter) yearFilter.addEventListener('change', filterDocuments);

    // Logika untuk menampilkan dan menyembunyikan modal tambah dokumen
    if (addDocBtn && addDocModal && closeDocModal) {
        addDocBtn.onclick = function() {
            addDocModal.classList.add('active');
        }
        closeDocModal.onclick = function() {
            addDocModal.classList.remove('active');
        }
        window.onclick = function(event) {
            if (event.target == addDocModal) {
                addDocModal.classList.remove('active');
            }
        }
    }

});

/* Transform specific <select> pada page ini menjadi custom dropdown UI (tanpa ubah HTML) */
