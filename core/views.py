# d:\kuliah\Gawe\ProjekCSR\myproject\core\views.py
from django.shortcuts import render, redirect
from datetime import date, timedelta
import random
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.contrib.humanize.templatetags.humanize import intcomma
import json

def dashboard_view(request):
    """
    View untuk menampilkan halaman dashboard.
    """
    # Data dummy untuk statistik
    total_kegiatan = 12
    kegiatan_selesai = 8
    total_anggaran = 1250000000  # 1.25 Miliar
    karyawan_aktif = 5

    # Kalkulasi persentase penyelesaian
    if total_kegiatan > 0:
        tingkat_penyelesaian = (kegiatan_selesai / total_kegiatan) * 100
    else:
        tingkat_penyelesaian = 0

    # Data dummy untuk tabel aktivitas terbaru
    recent_activities = [
        {
            'nama': 'Pelatihan UMKM Digital',
            'tanggal': date.today() - timedelta(days=2),
            'status': 'in_progress',
            'status_display': 'In Progress'
        },
        {
            'nama': 'Penanaman Mangrove Tahap II',
            'tanggal': date.today() - timedelta(days=5),
            'status': 'completed',
            'status_display': 'Completed'
        },
        {
            'nama': 'Bantuan Pendidikan Anak Pesisir',
            'tanggal': date.today() - timedelta(days=10),
            'status': 'completed',
            'status_display': 'Completed'
        },
    ]

    # Data dummy untuk chart (disiapkan sebagai JSON untuk JavaScript)
    chart_trend_kegiatan = {
        'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun'],
        'data': [5, 7, 6, 8, 10, 12]
    }
    chart_distribusi_kategori = {
        'labels': ['Pendidikan', 'Lingkungan', 'Kesehatan', 'Ekonomi'],
        'data': [25, 35, 15, 25]
    }
    chart_trend_anggaran = {
        'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun'],
        'data': [150, 180, 160, 200, 220, 250] # Dalam juta
    }

    context = {
        'total_kegiatan': total_kegiatan,
        'kegiatan_selesai': kegiatan_selesai,
        'tingkat_penyelesaian': tingkat_penyelesaian,
        'total_anggaran': f"Rp {intcomma(int(total_anggaran/1000000))} Jt",
        'karyawan_aktif': karyawan_aktif,
        'recent_activities': recent_activities,
        'chart_trend_kegiatan_json': json.dumps(chart_trend_kegiatan),
        'chart_distribusi_kategori_json': json.dumps(chart_distribusi_kategori),
        'chart_trend_anggaran_json': json.dumps(chart_trend_anggaran),
    }
    return render(request, 'core/dashboard.html', context)

def list_kegiatan_view(request):
    """
    View untuk menampilkan halaman daftar kegiatan.
    """
    dummy_kegiatan = [
        {'id': 1, 'nama': 'Program Beasiswa Cerdas', 'kategori': 'Pendidikan', 'tanggal': date(2023, 10, 15), 'status': 'completed', 'lokasi': 'Desa Pantai Makmur', 'anggaran': 150000000},
        {'id': 2, 'nama': 'Penanaman 10.000 Pohon Mangrove', 'kategori': 'Lingkungan', 'tanggal': date(2023, 11, 20), 'status': 'completed', 'lokasi': 'Kawasan Konservasi', 'anggaran': 85000000},
        {'id': 3, 'nama': 'Pelatihan Digital Marketing UMKM', 'kategori': 'Ekonomi', 'tanggal': date(2024, 1, 5), 'status': 'pending', 'lokasi': 'Balai Desa Sejahtera', 'anggaran': 50000000},
        {'id': 4, 'nama': 'Klinik Sehat Keliling', 'kategori': 'Kesehatan', 'tanggal': date(2024, 2, 12), 'status': 'in_progress', 'lokasi': 'Kecamatan Tegalrejo', 'anggaran': 250000000},
        {'id': 5, 'nama': 'Pembersihan Sungai Ciliwung', 'kategori': 'Lingkungan', 'tanggal': date(2024, 3, 1), 'status': 'pending', 'lokasi': 'Bantaran Sungai Ciliwung', 'anggaran': 75000000},
    ]
    
    # Menambahkan display name untuk status
    status_map = {'completed': 'Completed', 'pending': 'Pending', 'in_progress': 'In Progress'}
    for kegiatan in dummy_kegiatan:
        kegiatan['status_display'] = status_map.get(kegiatan['status'], 'N/A')

    context = {
        'kegiatan_list': dummy_kegiatan
    }
    return render(request, 'core/listkegiatan.html', context)

def login_view(request):
    """
    View untuk menampilkan halaman login.
    """
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        # Logika login statis
        if email == 'admin' and password == 'admin':
            # Jika berhasil, redirect ke dashboard
            return redirect('core:dashboard')
        else:
            # Jika gagal, kembali ke halaman login dengan pesan error
            return render(request, 'core/login.html', {'error': 'Email atau password salah.'})
    return render(request, 'core/login.html')

def docmanager_view(request):
    """
    View untuk menampilkan halaman document manager.
    """
    dummy_docs = [
        {
            'id': 1,
            'nama_file': 'Laporan_Kegiatan_Pendidikan_Q1.pdf',
            'program': 'Beasiswa Cerdas Nusantara',
            'tanggal_upload': date.today() - timedelta(days=10),
            'tipe': 'pdf',
            'url': '#'
        },
        {
            'id': 2,
            'nama_file': 'Dokumentasi_Penanaman_Mangrove.docx',
            'program': 'Hijaukan Pesisir',
            'tanggal_upload': date.today() - timedelta(days=25),
            'tipe': 'word',
            'url': '#'
        },
        {
            'id': 3,
            'nama_file': 'Anggaran_Bantuan_Medis_Desa.xlsx',
            'program': 'Klinik Sehat Warga',
            'tanggal_upload': date.today() - timedelta(days=40),
            'tipe': 'excel',
            'url': '#'
        },
        {
            'id': 4,
            'nama_file': 'Proposal_UMKM_Bangkit.pdf',
            'program': 'Ekonomi Kreatif Lokal',
            'tanggal_upload': date.today() - timedelta(days=55),
            'tipe': 'pdf',
            'url': '#'
        },
    ]
    context = {
        'documents': dummy_docs
    }
    return render(request, 'core/docmanager.html', context)

def eval_outcome_view(request):
    """
    View untuk menampilkan halaman evaluasi outcome.
    """
    dummy_evaluations = [
        {
            'id': 1,
            'nama_kegiatan': 'Program Beasiswa Cerdas untuk Anak-Anak Pesisir',
            'kategori': 'Pendidikan',
            'tanggal': date(2023, 10, 15),
            'status': 'completed',
            'lokasi': 'Desa Pantai Makmur',
            'anggaran': 150000000,
            'skor': 4,
            'catatan': 'Program berjalan lancar, dampak positif terlihat pada peningkatan minat belajar anak.'
        },
        {
            'id': 2,
            'nama_kegiatan': 'Penanaman 10.000 Pohon Mangrove di Kawasan Konservasi',
            'kategori': 'Lingkungan',
            'tanggal': date(2023, 11, 20),
            'status': 'completed',
            'lokasi': 'Kawasan Konservasi Mangrove',
            'anggaran': 85000000,
            'skor': 5,
            'catatan': 'Target penanaman tercapai, partisipasi masyarakat sangat tinggi.'
        },
        {
            'id': 3,
            'nama_kegiatan': 'Pelatihan Digital Marketing untuk UMKM Lokal',
            'kategori': 'Ekonomi',
            'tanggal': date(2024, 1, 5),
            'status': 'in-progress',
            'lokasi': 'Balai Desa Sejahtera',
            'anggaran': 50000000,
            'skor': None, # Belum dievaluasi
            'catatan': None
        },
    ]
    context = {
        'evaluations': dummy_evaluations
    }
    return render(request, 'core/evaloutcome.html', context)

def manage_user_view(request):
    """
    View untuk menampilkan halaman manajemen pengguna.
    """
    dummy_users = [
        {'id': 1, 'nama': 'Budi Santoso', 'email': 'budi.santoso@pertamina.com', 'role': 'Admin', 'role_code': 'admin'},
        {'id': 2, 'nama': 'Citra Lestari', 'email': 'citra.lestari@pertamina.com', 'role': 'Head CSR', 'role_code': 'head-csr'},
        {'id': 3, 'nama': 'Doni Firmansyah', 'email': 'doni.firmansyah@pertamina.com', 'role': 'Supervisor', 'role_code': 'supervisor'},
        {'id': 4, 'nama': 'Eka Putri', 'email': 'eka.putri@pertamina.com', 'role': 'CSR', 'role_code': 'csr'},
        {'id': 5, 'nama': 'Fajar Nugroho', 'email': 'fajar.nugroho@pertamina.com', 'role': 'CSR', 'role_code': 'csr'},
    ]
    context = {
        'users': dummy_users
    }
    return render(request, 'core/manageuser.html', context)

def export_data_view(request):
    """
    View untuk menampilkan halaman laporan dan ekspor data.
    """
    # Data dummy untuk ringkasan
    summary_data = {
        'total_kegiatan': 12,
        'kegiatan_selesai': 8,
        'total_anggaran': 1250000000,
        'tim_aktif': 4
    }

    context = {
        'total_kegiatan': summary_data['total_kegiatan'],
        'kegiatan_selesai': summary_data['kegiatan_selesai'],
        'total_anggaran': summary_data['total_anggaran'],
        'tim_aktif': summary_data['tim_aktif'],
    }
    return render(request, 'core/export.html', context)
