# d:\kuliah\Gawe\ProjekCSR\myproject\core\views.py
from django.shortcuts import render, redirect, get_object_or_404
from .models import ProgramCSR, DokumenCSR, FotoCSR, EvaluasiOutcome, User
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.humanize.templatetags.humanize import intcomma
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth, TruncYear
import json
from datetime import datetime

def dashboard_view(request):
    """
    View untuk menampilkan halaman dashboard.
    """
    kegiatan_list = ProgramCSR.objects.all()

    # 1. Statistik untuk Kartu
    total_kegiatan = kegiatan_list.count()
    status_counts = kegiatan_list.values('status').annotate(count=Count('status'))
    total_anggaran = kegiatan_list.aggregate(total=Sum('anggaran'))['total'] or 0

    status_data = {item['status']: item['count'] for item in status_counts}
    kegiatan_selesai = status_data.get('completed', 0)
    kegiatan_berjalan = status_data.get('in-progress', 0)

    # 2. Data untuk Chart Distribusi Program (Pie Chart)
    kategori_dist = kegiatan_list.values('kategori').annotate(count=Count('kategori')).order_by('-count')
    chart_distribusi_kategori = {
        "labels": [item['kategori'] for item in kategori_dist],
        "data": [item['count'] for item in kategori_dist]
    }

    # 3. Data untuk Aktivitas Terbaru
    recent_activities = kegiatan_list.order_by('-tanggal')[:5]

    # 4. Data untuk Trend Kegiatan (Line Chart) - Contoh per bulan
    trend_kegiatan = kegiatan_list.annotate(month=TruncMonth('tanggal')).values('month').annotate(count=Count('id')).order_by('month')
    chart_trend_kegiatan = {
        "labels": [item['month'].strftime('%b %Y') for item in trend_kegiatan],
        "data": [item['count'] for item in trend_kegiatan]
    }

    # 5. Data untuk Trend Anggaran (Bar Chart) - per bulan
    trend_anggaran = kegiatan_list.annotate(month=TruncMonth('tanggal')).values('month').annotate(total=Sum('anggaran')).order_by('month')
    chart_trend_anggaran = {
        "labels": [item['month'].strftime('%b %Y') for item in trend_anggaran],
        # Bagi dengan 1,000,000 untuk menampilkan dalam jutaan
        "data": [float(item['total'] / 1000000) if item['total'] else 0 for item in trend_anggaran]
    }

    context = {
        'total_kegiatan': total_kegiatan,
        'kegiatan_selesai': kegiatan_selesai,
        'kegiatan_berjalan': kegiatan_berjalan,
        'total_anggaran': total_anggaran,
        'recent_activities': recent_activities,
        'chart_distribusi_kategori_json': json.dumps(chart_distribusi_kategori),
        'chart_trend_kegiatan_json': json.dumps(chart_trend_kegiatan),
        'chart_trend_anggaran_json': json.dumps(chart_trend_anggaran),
    }
    return render(request, 'core/dashboard.html', context)

def list_kegiatan_view(request):
    """
    View untuk menampilkan halaman daftar kegiatan.
    """
    if request.method == 'POST':
        # Ambil data dari form
        nama = request.POST.get('nama_kegiatan')
        tanggal = request.POST.get('tanggal')
        lokasi = request.POST.get('lokasi')
        kategori = request.POST.get('kategori')
        deskripsi = request.POST.get('deskripsi')
        anggaran = request.POST.get('anggaran')

        # Buat objek ProgramCSR baru
        new_program = ProgramCSR(
            nama_kegiatan=nama,
            tanggal=tanggal,
            lokasi=lokasi,
            kategori=kategori,
            deskripsi=deskripsi,
            anggaran=anggaran,
            status='pending'  # Status default saat kegiatan baru dibuat
        )
        new_program.save()

        # Simpan gambar galeri
        gambar_utama_index = request.POST.get('gambar_utama_choice')
        for i, file in enumerate(request.FILES.getlist('gallery_images')):
            is_utama = (str(i) == gambar_utama_index)
            FotoCSR.objects.create(program=new_program, image=file, is_utama=is_utama)

        # Simpan file dokumen yang diunggah
        for file in request.FILES.getlist('dokumen'):
            DokumenCSR.objects.create(program=new_program, file=file)

        # Redirect kembali ke halaman daftar kegiatan setelah menyimpan
        return redirect('core:list_kegiatan')

    # Jika metodenya GET, tampilkan daftar kegiatan
    kegiatan_list = ProgramCSR.objects.order_by('-tanggal') # Urutkan berdasarkan tanggal terbaru
    context = {'kegiatan_list': kegiatan_list}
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

from itertools import chain

import os

def get_file_info(filename):
    """Helper function to determine file type and extension from filename."""
    name, ext = os.path.splitext(filename)
    ext = ext.lower().replace('.', '') # get '.pdf' -> 'pdf'
    
    filename_lower = filename.lower()
    file_type = 'other'
    if ext == 'pdf': file_type = 'pdf'
    elif ext in ['doc', 'docx']: file_type = 'word'
    elif ext in ['xls', 'xlsx']: file_type = 'excel'
    elif ext in ['jpg', 'jpeg', 'png', 'gif', 'webp']: file_type = 'image'
        
    return file_type, ext

def docmanager_view(request):
    """
    View untuk menampilkan halaman document manager.
    """
    # 1. Ambil semua dokumen dari model DokumenCSR
    dokumen_list = DokumenCSR.objects.select_related('program').all()

    # 2. Ambil semua gambar dari model FotoCSR
    foto_list = FotoCSR.objects.select_related('program').all()

    #    Kita ubah menjadi list of dictionaries agar seragam di template
    combined_list = []
    for doc in dokumen_list:
        file_type, extension = get_file_info(doc.file.name)
        combined_list.append({
            'type': 'document', 
            'file_type': file_type, 
            'extension': extension, 
            'instance': doc, 
            'date': doc.program.tanggal,
            'clean_name': os.path.basename(doc.file.name)
        })

    for foto in foto_list:
        file_type, extension = get_file_info(foto.image.name)
        combined_list.append({
            'type': 'image', 
            'file_type': 'image', 
            'extension': extension, 
            'instance': foto, 
            'date': foto.program.tanggal,
            'clean_name': os.path.basename(foto.image.name)
        })

    # 3. Urutkan daftar gabungan berdasarkan tanggal (dari yang terbaru)
    combined_list.sort(key=lambda x: x['date'], reverse=True)

    # 4. Ambil daftar unik nama kegiatan untuk filter
    unique_programs = ProgramCSR.objects.order_by('nama_kegiatan').values_list('nama_kegiatan', flat=True).distinct()

    context = {'all_documents': combined_list, 'unique_programs': unique_programs}
    return render(request, 'core/docmanager.html', context)
def eval_outcome_view(request):
    """
    View untuk menampilkan halaman evaluasi outcome.
    """
    # Ambil hanya kegiatan yang sudah selesai untuk dievaluasi
    # Gunakan select_related untuk efisiensi query ke tabel evaluasi
    evaluations_list = ProgramCSR.objects.filter(
        status__in=['completed', 'in_progress']
    ).select_related('evaluasi').order_by('-tanggal')
    context = {
        'evaluations': evaluations_list
    }
    return render(request, 'core/evaloutcome.html', context)

def save_evaluasi_view(request):
    """
    View untuk menyimpan data evaluasi outcome.
    """
    if request.method == 'POST':
        program_id = request.POST.get('program_id')
        skor = request.POST.get('rating')
        catatan = request.POST.get('catatan')
        program = get_object_or_404(ProgramCSR, pk=program_id)

        # Buat atau update evaluasi
        EvaluasiOutcome.objects.update_or_create(
            program=program,
            defaults={'skor': skor, 'catatan': catatan}
        )

        # Tandai program sebagai sudah dievaluasi
        program.evaluation_status = 'marked'
        program.save()

        return redirect('core:eval_outcome')
    return redirect('core:eval_outcome')

def delete_evaluasi_view(request, pk):
    """
    View untuk menghapus objek EvaluasiOutcome.
    """
    # Pastikan hanya request POST yang diizinkan untuk menghapus
    if request.method == 'POST':
        evaluasi = get_object_or_404(EvaluasiOutcome, pk=pk)
        program = evaluasi.program

        # Hapus evaluasi
        evaluasi.delete()

        # Update status program kembali menjadi 'unmarked'
        program.evaluation_status = 'unmarked'
        program.save()

    return redirect('core:eval_outcome')

def manage_user_view(request):
    """
    View untuk menampilkan halaman manajemen pengguna.
    """
    # Logika untuk mengambil data pengguna dari database bisa ditambahkan di sini.
    context = {}
    return render(request, 'core/manageuser.html', context)

def export_data_view(request):
    """
    View untuk menampilkan halaman laporan dan ekspor data.
    """
    kegiatan_list = ProgramCSR.objects.all()

    # 1. Statistik untuk Data Summary (mirip dengan dashboard)
    total_kegiatan = kegiatan_list.count()
    status_counts = kegiatan_list.values('status').annotate(count=Count('status'))
    total_anggaran = kegiatan_list.aggregate(total=Sum('anggaran'))['total'] or 0

    status_data = {item['status']: item['count'] for item in status_counts}
    kegiatan_selesai = status_data.get('completed', 0)

    # 2. Menghitung jumlah tim/karyawan yang aktif (unik)
    # Jika tidak ada user yang terkait dengan kegiatan, akan bernilai 0.
    # Sesuai permintaan, jika 0, tampilkan 1 sebagai default.
    tim_aktif_count = User.objects.filter(programs__in=kegiatan_list).distinct().count()
    tim_aktif = tim_aktif_count if tim_aktif_count > 0 else 1

    context = {
        'total_kegiatan': total_kegiatan,
        'kegiatan_selesai': kegiatan_selesai,
        'total_anggaran': total_anggaran,
        'tim_aktif': tim_aktif,
    }
    return render(request, 'core/export.html', context)

def edit_kegiatan_view(request, pk):
    """
    View untuk mengedit kegiatan yang sudah ada.
    """
    kegiatan = get_object_or_404(ProgramCSR, pk=pk)
    if request.method == 'POST':
        kegiatan.nama_kegiatan = request.POST.get('nama_kegiatan')
        kegiatan.tanggal = request.POST.get('tanggal')
        kegiatan.lokasi = request.POST.get('lokasi')
        kegiatan.kategori = request.POST.get('kategori')
        kegiatan.deskripsi = request.POST.get('deskripsi')
        kegiatan.anggaran = request.POST.get('anggaran')
        kegiatan.status = request.POST.get('status')

        # Logika untuk menghapus gambar yang ada
        gambar_to_delete_ids = request.POST.getlist('hapus_gambar')
        if gambar_to_delete_ids:
            gambar_to_delete = FotoCSR.objects.filter(pk__in=gambar_to_delete_ids, program=kegiatan)
            for pic in gambar_to_delete:
                pic.image.delete(save=False)
            gambar_to_delete.delete()

        # Logika untuk set gambar utama baru dari yang sudah ada
        gambar_utama_id = request.POST.get('set_gambar_utama')
        if gambar_utama_id:
            # Reset semua gambar utama lainnya
            kegiatan.foto.update(is_utama=False)
            # Set gambar utama yang baru
            FotoCSR.objects.filter(pk=gambar_utama_id, program=kegiatan).update(is_utama=True)

        # Logika untuk menambah gambar baru
        gambar_utama_choice_new = request.POST.get('gambar_utama_choice_new')
        new_images = request.FILES.getlist('gallery_images_new')
        if new_images:
            # Jika ada gambar baru yang dipilih sebagai utama, reset yang lama
            if gambar_utama_choice_new is not None:
                kegiatan.foto.update(is_utama=False)

            for i, file in enumerate(new_images):
                is_utama = (str(i) == gambar_utama_choice_new)
                FotoCSR.objects.create(program=kegiatan, image=file, is_utama=is_utama)

        # Logika untuk menambah dokumen baru
        for file in request.FILES.getlist('dokumen_baru'):
            DokumenCSR.objects.create(program=kegiatan, file=file)

        # Logika untuk menghapus dokumen yang ada
        dokumen_to_delete_ids = request.POST.getlist('hapus_dokumen')
        if dokumen_to_delete_ids:
            dokumen_to_delete = DokumenCSR.objects.filter(pk__in=dokumen_to_delete_ids, program=kegiatan)
            for doc in dokumen_to_delete:
                doc.file.delete(save=False) # Hapus file dari storage
            dokumen_to_delete.delete()

        kegiatan.save()
        
        return redirect('core:list_kegiatan')

    # Jika metodenya GET, kirim data galeri sebagai JSON untuk modal
    return JsonResponse({}) # Cukup kembalikan JSON kosong, karena tidak ada data dinamis yang perlu di-load

def get_kegiatan_detail_json(request, pk):
    """
    Mengembalikan detail lengkap kegiatan dalam format JSON.
    """
    # Gunakan select_related untuk mengambil data evaluasi terkait dalam satu query
    kegiatan = get_object_or_404(ProgramCSR.objects.select_related('evaluasi').prefetch_related('dokumen'), pk=pk)
    
    dokumen_list = [{'id': doc.id, 'name': os.path.basename(doc.file.name), 'url': doc.file.url} for doc in kegiatan.dokumen.all()]
    gallery_list = [{'id': img.id, 'url': img.image.url, 'name': os.path.basename(img.image.name), 'is_utama': img.is_utama} for img in kegiatan.foto.all()]

    # Siapkan data evaluasi jika ada
    evaluasi_data = None
    if hasattr(kegiatan, 'evaluasi'):
        evaluasi_data = {
            'skor': kegiatan.evaluasi.skor,
            'catatan': kegiatan.evaluasi.catatan,
        }

    data = {
        'pk': kegiatan.pk,
        'nama_kegiatan': kegiatan.nama_kegiatan,
        'status_class': kegiatan.status,
        'status_display': kegiatan.get_status_display(),
        'kategori': kegiatan.get_kategori_display(),
        'kategori_value': kegiatan.kategori, # Menambahkan nilai asli untuk form
        'deskripsi': kegiatan.deskripsi,
        'tanggal': kegiatan.tanggal.strftime('%d %b %Y'),
        'lokasi': kegiatan.lokasi,
        'anggaran': f"Rp {intcomma(int(kegiatan.anggaran))}",
        'dokumen': dokumen_list,
        'gallery': gallery_list,
        'evaluasi': evaluasi_data, # Tambahkan data evaluasi ke JSON
    }
    return JsonResponse(data)

def delete_kegiatan_view(request, pk):
    """
    View untuk menghapus kegiatan.
    """
    kegiatan = get_object_or_404(ProgramCSR, pk=pk)
    if request.method == 'POST':
        kegiatan.delete()
        return redirect('core:list_kegiatan')
    
    # Jika diakses via GET, bisa tampilkan halaman konfirmasi (opsional)
    # Untuk saat ini, kita asumsikan hanya POST yang diizinkan.
    return redirect('core:list_kegiatan')
