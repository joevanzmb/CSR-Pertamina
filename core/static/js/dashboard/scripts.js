// scripts.js

// Data untuk grafik
const trendKegiatanData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May'],
    datasets: [{
        label: 'Jumlah Kegiatan CSR per Bulan',
        data: [1, 2, 3, 4, 5],
        borderColor: '#3498db',
        backgroundColor: 'rgba(52, 152, 219, 0.2)',
        fill: true,
    }]
};

const distribusiProgramData = {
    labels: ['Program 1', 'Program 2', 'Program 3'],
    datasets: [{
        label: 'Distribusi Program CSR',
        data: [50, 30, 20],
        backgroundColor: ['#3498db', '#2ecc71', '#f39c12'],
    }]
};

// Konfigurasi grafik
const trendKegiatanConfig = {
    type: 'line',
    data: trendKegiatanData,
    options: {
        responsive: true,
        plugins: {
            legend: {
                position: 'top',
            },
        },
    }
};

const distribusiProgramConfig = {
    type: 'pie',
    data: distribusiProgramData,
};

// Inisialisasi grafik
window.onload = () => {
    const ctxTrendKegiatan = document.getElementById('trendKegiatan').getContext('2d');
    const ctxDistribusiProgram = document.getElementById('distribusiProgram').getContext('2d');

    new Chart(ctxTrendKegiatan, trendKegiatanConfig);
    new Chart(ctxDistribusiProgram, distribusiProgramConfig);
};