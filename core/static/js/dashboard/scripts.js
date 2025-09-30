// Dummy data untuk grafik

// Trend Kegiatan Bulanan
new Chart(document.getElementById("trendKegiatan"), {
    type: "line",
    data: {
        labels: ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun"],
        datasets: [{
            label: "Jumlah Kegiatan",
            data: [1, 2, 3, 2, 4, 5],
            borderColor: "#2563eb",
            backgroundColor: "rgba(37, 99, 235, 0.2)",
            fill: true,
            tension: 0.4
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        layout: {
            padding: 50
        }
    }

});

// Distribusi Program (Pie Chart)
new Chart(document.getElementById("distribusiProgram"), {
    type: "pie",
    data: {
        labels: ["Pendidikan", "Lingkungan", "Kesehatan", "Ekonomi"],
        datasets: [{
            data: [5, 3, 4, 2],
            backgroundColor: ["#47c776ff", "#4269bdff", "#cc893bff", "#8762c7ff"]
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        layout: {
            padding: 50
        }
    }
});

// Trend Anggaran Bulanan
const trendAnggaranCanvas = document.getElementById("trendAnggaran");
const trendAnggaranCtx = trendAnggaranCanvas.getContext("2d");

// Membuat gradient vertikal
const gradient = trendAnggaranCtx.createLinearGradient(0, 0, 0, 400); // x0, y0, x1, y1
gradient.addColorStop(0, 'rgba(134, 239, 172, 1)'); // Warna terang di atas (mulai)
gradient.addColorStop(1, 'rgba(22, 163, 74, 1)');   // Warna gelap di bawah (selesai)

new Chart(trendAnggaranCanvas, {
    type: "bar",
    data: {
        labels: ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun"],
        datasets: [{
            label: "Anggaran (juta)",
            data: [10, 20, 15, 25, 30, 35],
            backgroundColor: gradient
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        layout: {
            padding: 50
        }
    }
});
