// Menghapus atau mengedit pengguna
document.querySelectorAll('.edit-btn').forEach(button => {
    button.addEventListener('click', (e) => {
        e.preventDefault(); // Mencegah link berpindah halaman
        alert("Fitur edit akan segera tersedia.");
    });
});

document.querySelectorAll('.delete-btn').forEach(button => {
    button.addEventListener('click', (e) => {
        e.preventDefault(); // Mencegah link berpindah halaman
        if (confirm("Apakah Anda yakin ingin menghapus pengguna ini?")) {
            alert("Fitur hapus pengguna akan segera tersedia.");
        }
    });
});
