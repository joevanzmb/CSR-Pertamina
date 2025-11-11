document.addEventListener('DOMContentLoaded', function () {
    /**
     * Fungsi untuk menginisialisasi chart.
     * @param {string} canvasId - ID dari elemen canvas.
     * @param {object} chartConfig - Konfigurasi untuk Chart.js.
     */
    function initChart(canvasId, chartConfig) {
        const canvas = document.getElementById(canvasId);
        if (canvas) {
            const chartData = JSON.parse(canvas.dataset.chartData);
            const ctx = canvas.getContext('2d');

            // Gabungkan data dari HTML dengan konfigurasi dasar
            const finalConfig = { ...chartConfig };
            finalConfig.data.labels = chartData.labels;
            finalConfig.data.datasets[0].data = chartData.data;

            new Chart(ctx, finalConfig);
        }
    }

    // Konfigurasi untuk Chart 1: Trend Jumlah Kegiatan (Line Chart)
    const trendKegiatanConfig = {
        type: 'line',
        data: {
            datasets: [{
                label: 'Jumlah Kegiatan',
                borderColor: '#005BAC',
                backgroundColor: 'rgba(0, 91, 172, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    };

    // Konfigurasi untuk Chart 2: Distribusi Kategori (Doughnut Chart)
    const distribusiKategoriConfig = {
        type: 'doughnut',
        data: {
            datasets: [{
                label: 'Distribusi',
                backgroundColor: ['#2EA2EF', '#A6B43D', '#C78878', '#F59E0B', '#8B5CF6'],
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    };

    // Konfigurasi untuk Chart 3: Trend Anggaran (Bar Chart)
    const trendAnggaranConfig = {
        type: 'bar',
        data: {
            datasets: [{
                label: 'Anggaran (Juta Rp)',
                backgroundColor: function (context) {
                    const chart = context.chart;
                    const { ctx, chartArea } = chart;

                    if (!chartArea) {
                        // Gradien belum bisa dibuat jika area chart belum terdefinisi
                        return null;
                    }
                    // Membuat gradasi linear vertikal (dari bawah ke atas)
                    const gradient = ctx.createLinearGradient(0, chartArea.bottom, 0, chartArea.top);
                    gradient.addColorStop(0, 'rgba(171, 195, 55, 0.6)'); // Warna awal (lebih transparan di bawah)
                    gradient.addColorStop(1, 'rgba(0, 114, 188, 0.9)');   // Warna akhir (lebih pekat di atas)
                    return gradient;
                }
            }]
        },
        options: { responsive: true, maintainAspectRatio: false }
    };

    // Inisialisasi semua chart
    initChart('trendKegiatanChart', trendKegiatanConfig);
    initChart('distribusiKategoriChart', distribusiKategoriConfig);
    initChart('trendAnggaranChart', trendAnggaranConfig);
});