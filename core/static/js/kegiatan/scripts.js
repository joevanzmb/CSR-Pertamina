document.addEventListener("DOMContentLoaded", function() {
    const searchInput = document.querySelector('.search-input');
    const filterStatus = document.querySelector('.filter-status');
    const filterProgram = document.querySelector('.filter-program');
    const kegiatanItems = document.querySelectorAll('.kegiatan-item');

    searchInput.addEventListener('input', filterList);
    filterStatus.addEventListener('change', filterList);
    filterProgram.addEventListener('change', filterList);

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
});
