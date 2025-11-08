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

/* Transform specific <select> pada page ini menjadi custom dropdown UI (tanpa ubah HTML) */
(function(){
  const selSelector = '.top-bar select, .filter-box select, .doc-filters select, #doc-filters select';
  function init() {
    const selects = document.querySelectorAll(selSelector);
    if (!selects.length) return;
    selects.forEach(original => {
      if (original.dataset.customized === '1') return;
      original.dataset.customized = '1';
      original.style.display = 'none';

      const wrapper = document.createElement('div');
      wrapper.className = 'custom-select';
      original.parentNode.insertBefore(wrapper, original);
      wrapper.appendChild(original);

      const trigger = document.createElement('button');
      trigger.type = 'button';
      trigger.className = 'custom-select-trigger';
      trigger.setAttribute('aria-haspopup','listbox');
      trigger.setAttribute('aria-expanded','false');

      const label = document.createElement('span');
      label.className = 'trigger-label';
      label.textContent = original.options[original.selectedIndex]?.text || '';

      const caret = document.createElement('span');
      caret.className = 'trigger-icon';
      caret.innerHTML = '&#x25BE;';

      trigger.appendChild(label);
      trigger.appendChild(caret);
      wrapper.appendChild(trigger);

      const panel = document.createElement('div');
      panel.className = 'custom-options';
      panel.setAttribute('role','listbox');

      Array.from(original.options).forEach((opt, idx) => {
        const item = document.createElement('div');
        item.className = 'custom-option';
        item.setAttribute('data-value', opt.value);
        item.setAttribute('role','option');
        if (idx === original.selectedIndex) item.classList.add('selected');

        const txt = document.createElement('span');
        txt.className = 'opt-text';
        txt.textContent = opt.textContent;

        item.appendChild(txt);
        item.addEventListener('click', function(){
          panel.querySelectorAll('.custom-option').forEach(x=>x.classList.remove('selected'));
          item.classList.add('selected');
          label.textContent = opt.textContent;
          original.value = opt.value;
          original.dispatchEvent(new Event('change',{ bubbles: true }));
          closeAll();
        });
        panel.appendChild(item);
      });

      wrapper.appendChild(panel);

      function closeAll() {
        document.querySelectorAll('.custom-select.open').forEach(el=>{
          el.classList.remove('open');
          const trg = el.querySelector('.custom-select-trigger');
          if (trg) trg.setAttribute('aria-expanded','false');
        });
      }

      trigger.addEventListener('click', function(e){
        const isOpen = wrapper.classList.contains('open');
        closeAll();
        if (!isOpen) {
          wrapper.classList.add('open');
          trigger.setAttribute('aria-expanded','true');
        }
      });

      document.addEventListener('click', function(e) {
        if (!wrapper.contains(e.target)) {
          closeAll();
        }
      });
    });
  }

  // Jalankan fungsi init setelah konten halaman sepenuhnya dimuat
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
