# d:\kuliah\Gawe\ProjekCSR\myproject\core\views.py
from django.shortcuts import render, redirect, get_object_or_404
from .models import ProgramCSR, DokumenCSR, FotoCSR, EvaluasiOutcome, User, TEAM_CHOICES
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.humanize.templatetags.humanize import intcomma
from django.db.models import Count, Sum, Avg
from django.db.models.functions import TruncMonth, TruncYear
from django.contrib import messages
import json
from datetime import datetime
from django.views.decorators.http import require_POST, require_GET
from django.utils import timezone

@login_required
def dashboard_view(request):
    """
    View untuk menampilkan halaman dashboard.
    """
    user = request.user
    kegiatan_list = ProgramCSR.objects.all() # Default untuk Admin & Head CSR

    # Filter data berdasarkan role
    if user.role == 'CSR':
        # Hanya kegiatan yang dibuat oleh user ini
        kegiatan_list = ProgramCSR.objects.filter(karyawan=user)
    elif user.role == 'SUP': # Supervisor
        # Filter kegiatan dari CSR Staff yang diawasi oleh supervisor ini
        team_csr_users = user.team_members.all() # Mengambil semua CSR Staff yang supervisornya adalah user ini
        kegiatan_list = ProgramCSR.objects.filter(karyawan__in=team_csr_users)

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

@login_required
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

        karyawan_ids = request.POST.getlist('karyawan') # Ambil daftar ID karyawan
        # Buat objek ProgramCSR baru
        new_program = ProgramCSR(
            nama_kegiatan=nama,
            penanggung_jawab=request.user, # Tetapkan user sebagai penanggung jawab
            tanggal=tanggal,
            lokasi=lokasi,
            kategori=kategori,
            deskripsi=deskripsi,
            anggaran=anggaran,
            status='pending'  # Status default saat kegiatan baru dibuat
        )
        new_program.save()

        # Tambahkan user yang membuat ke daftar jika belum ada
        if str(request.user.id) not in karyawan_ids:
            karyawan_ids.append(str(request.user.id))

        # Set karyawan yang terlibat dalam kegiatan
        new_program.karyawan.set(karyawan_ids)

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
    user = request.user
    kegiatan_list = ProgramCSR.objects.prefetch_related('foto', 'karyawan') # Default untuk Admin & Head CSR

    # Filter data berdasarkan role untuk halaman daftar kegiatan
    if user.role == 'CSR':
        # Hanya kegiatan yang dibuat oleh user ini
        kegiatan_list = ProgramCSR.objects.filter(karyawan=user).prefetch_related('foto', 'karyawan')
    elif user.role == 'SUP': # Supervisor
        # Supervisor melihat semua kegiatan dari timnya
        team_csr_users = user.team_members.all()
        kegiatan_list = ProgramCSR.objects.filter(karyawan__in=team_csr_users).prefetch_related('foto', 'karyawan')
    elif user.role == 'HEAD': # Head CSR
        # Head CSR melihat semua kegiatan yang tidak lagi berstatus 'pending'.
        kegiatan_list = ProgramCSR.objects.exclude(status='pending')

    # Ambil daftar semua user dengan role CSR untuk dropdown
    csr_staff_list = User.objects.filter(role='CSR').order_by('first_name')

    kegiatan_list = kegiatan_list.order_by('-tanggal')
    context = {
        'kegiatan_list': kegiatan_list,
        # Kirim TEAM_CHOICES ke template untuk dropdown
        'team_choices': TEAM_CHOICES,
        'csr_staff_list': csr_staff_list, # Kirim daftar staf ke template
    }
    return render(request, 'core/listkegiatan.html', context)

def login_view(request):
    """
    View untuk menampilkan halaman login.
    """
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Coba cari user berdasarkan email
        try:
            user_by_email = User.objects.get(email=email)
            # Autentikasi menggunakan username yang ditemukan dan password
            user = authenticate(request, username=user_by_email.username, password=password)
        except User.DoesNotExist:
            user = None

        if user is not None:
            login(request, user)
            return redirect('core:dashboard')  # Redirect ke dashboard setelah login berhasil
        else:
            # Jika gagal, kembali ke halaman login dengan pesan error
            # Render ulang halaman login dengan pesan error
            return render(request, 'core/login.html', {'error': 'Email atau password salah.'})

    return render(request, 'core/login.html')

@login_required
def logout_view(request):
    logout(request)
    return redirect('core:login')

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

@login_required
def docmanager_view(request):
    """
    View untuk menampilkan halaman document manager.
    """
    user = request.user
    
    if request.method == 'POST' and request.POST.get('action') == 'add_document':
        program_id = request.POST.get('program_id')
        dokumen_files = request.FILES.getlist('dokumen_baru')
        gambar_files = request.FILES.getlist('gambar_baru')

        if not program_id:
            messages.error(request, "Anda harus memilih kegiatan terkait.")
            return redirect('core:docmanager')

        program = get_object_or_404(ProgramCSR, pk=program_id)

        # Simpan file dokumen yang diunggah
        for file in dokumen_files:
            DokumenCSR.objects.create(program=program, file=file)

        # Simpan file gambar yang diunggah
        for file in gambar_files:
            FotoCSR.objects.create(program=program, image=file, is_utama=False)

        messages.success(request, f"File berhasil ditambahkan ke kegiatan '{program.nama_kegiatan}'.")
        return redirect('core:docmanager')


    # 1. Ambil semua dokumen dari model DokumenCSR
    dokumen_list = DokumenCSR.objects.select_related('program').prefetch_related('program__karyawan').all()

    # 2. Ambil semua gambar dari model FotoCSR
    foto_list = FotoCSR.objects.select_related('program').prefetch_related('program__karyawan').all()

    # Filter berdasarkan role
    all_programs_for_modal = ProgramCSR.objects.all().order_by('-tanggal')
    if user.role == 'CSR':
        dokumen_list = dokumen_list.filter(program__karyawan=user)
        foto_list = foto_list.filter(program__karyawan=user)
        all_programs_for_modal = all_programs_for_modal.filter(karyawan=user)
    elif user.role == 'SUP': # Supervisor
        team_csr_users = user.team_members.all()
        dokumen_list = dokumen_list.filter(program__karyawan__in=team_csr_users)
        foto_list = foto_list.filter(program__karyawan__in=team_csr_users)
        all_programs_for_modal = all_programs_for_modal.filter(karyawan__in=team_csr_users)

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

    # 5. Ambil daftar tahun unik untuk filter
    unique_year_dates = ProgramCSR.objects.dates('tanggal', 'year', order='DESC')
    unique_years = [d.year for d in unique_year_dates]

    context = {
        'all_documents': combined_list, 
        'all_programs_for_modal': all_programs_for_modal,
        'unique_programs': unique_programs,
        'unique_years': unique_years
    }
    return render(request, 'core/docmanager.html', context)

@login_required
@require_POST
def delete_document_view(request, item_type, pk):
    """
    View untuk menghapus DokumenCSR atau FotoCSR.
    """
    user = request.user
    try:
        if item_type == 'document':
            obj = get_object_or_404(DokumenCSR, pk=pk)
            # Cek izin: hanya user terkait atau admin/head yang bisa hapus
            if user not in obj.program.karyawan.all() and user.role not in ['ADMIN', 'HEAD', 'SUP']:
                messages.error(request, "Anda tidak memiliki izin untuk menghapus file ini.")
                return redirect('core:docmanager')
            obj.file.delete(save=False) # Hapus file dari storage
            obj.delete()
        elif item_type == 'image':
            obj = get_object_or_404(FotoCSR, pk=pk)
            if user not in obj.program.karyawan.all() and user.role not in ['ADMIN', 'HEAD', 'SUP']:
                messages.error(request, "Anda tidak memiliki izin untuk menghapus file ini.")
                return redirect('core:docmanager')
            obj.image.delete(save=False) # Hapus file dari storage
            obj.delete()
        messages.success(request, "File berhasil dihapus.")
    except Exception as e:
        messages.error(request, f"Terjadi kesalahan saat menghapus file: {e}")

    return redirect('core:docmanager')

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ProgramCSR, EvaluasiOutcome

@login_required
def evaluasi_outcome_view(request):
    user = request.user

    if user.role == 'HEAD':
        evaluations = ProgramCSR.objects.filter(status='completed').order_by('-tanggal')
    elif user.role == 'SUP':
        team_csr_users = user.team_members.all()
        evaluations = ProgramCSR.objects.filter(status='completed', karyawan__in=team_csr_users).distinct().order_by('-tanggal')
    else:
        evaluations = ProgramCSR.objects.filter(karyawan=user).order_by('-tanggal')

    # Cek hanya Head yang bisa evaluasi
    for p in evaluations:
        if user.role == 'HEAD':
            p.has_evaluated = p.evaluasi.filter(evaluator=user).exists()
        else:
            p.has_evaluated = True  # SUP/CSR selalu True supaya tidak muncul form evaluasi

    context = {
        'evaluations': evaluations
    }
    return render(request, 'core/evaloutcome.html', context)




@login_required
def save_evaluasi_view(request):
    if request.method == 'POST':
        program_id = request.POST.get('program_id')
        skor = request.POST.get('rating')
        catatan = request.POST.get('catatan', '')

        program = get_object_or_404(ProgramCSR, pk=program_id)
        user = request.user

        # Hanya Head yang bisa evaluasi
        if user.role != 'HEAD':
            messages.error(request, "Hanya Head yang dapat melakukan evaluasi.")
            return redirect('core:eval_outcome')

        try:
            skor = int(skor)
            if skor < 1 or skor > 5:
                raise ValueError
        except (ValueError, TypeError):
            messages.error(request, "Skor evaluasi harus berupa angka 1–5.")
            return redirect('core:eval_outcome')

        # Update atau buat evaluasi baru
        evaluasi, created = EvaluasiOutcome.objects.update_or_create(
            program=program,
            evaluator=user,
            defaults={'skor': skor, 'catatan': catatan}
        )

        # Tandai program sebagai 'marked'
        program.evaluation_status = 'marked'
        program.save()

        messages.success(request, "Evaluasi berhasil disimpan.")
        return redirect('core:eval_outcome')

@login_required
def delete_evaluasi_view(request, pk):
    if request.user.role not in ['HEAD']:
        messages.error(request, "Anda tidak memiliki izin untuk menghapus evaluasi.")
        return redirect('core:eval_outcome')

    if request.method == 'POST':
        evaluasi = get_object_or_404(EvaluasiOutcome, pk=pk)
        program = evaluasi.program
        evaluasi.delete()

        # Update status program jika tidak ada evaluasi tersisa
        if not program.evaluasi.exists():
            program.evaluation_status = 'unmarked'
            program.save()

        messages.success(request, "Evaluasi berhasil dihapus.")

    return redirect('core:eval_outcome')


@login_required
def manage_user_view(request):
    """
    View untuk manajemen pengguna.
    - HEAD & ADMIN: lihat semua user, tambah, edit, hapus.
    - SPV & STAFF: lihat dan edit akun sendiri.
    """
    user = request.user

    # Ambil semua user sesuai role
    if user.role in ['HEAD', 'ADMIN']:
        users = User.objects.all().order_by('first_name')
    else:  # SPV / STAFF
        users = User.objects.filter(id=user.id)

    supervisors = User.objects.filter(role='SUP').order_by('first_name')
    teams = [{'id': choice[0], 'name': choice[1]} for choice in TEAM_CHOICES]

    if request.method == 'POST':
        action = request.POST.get('action')  # "add", "edit", "delete"

        if action == 'add':
            if user.role not in ['HEAD', 'ADMIN']:
                messages.error(request, "Anda tidak memiliki izin untuk menambah user.")
                return redirect('core:manage_user')

            nama_lengkap = request.POST.get('nama')
            email = request.POST.get('email')
            role = request.POST.get('role')
            team_id = request.POST.get('team')  # dari dropdown
            password = request.POST.get('password')

            nama_parts = nama_lengkap.split(' ', 1)
            first_name = nama_parts[0]
            last_name = nama_parts[1] if len(nama_parts) > 1 else ''
            username = email.split('@')[0]

            # Validasi unik
            if User.objects.filter(username=username).exists():
                messages.error(request, f"Username '{username}' sudah ada.")
                return redirect('core:manage_user')
            if User.objects.filter(email=email).exists():
                messages.error(request, f"Email '{email}' sudah terdaftar.")
                return redirect('core:manage_user')

            new_user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role=role
            )

            # Set tim jika role CSR/SUP
            if role in ['CSR', 'SUP'] and team_id:
                new_user.team = team_id
                new_user.save()

            # Set supervisor otomatis jika role CSR
            if role == 'CSR' and team_id:
                supervisor_obj = User.objects.filter(role='SUP', team=team_id).first()
                if supervisor_obj:
                    new_user.supervisor = supervisor_obj
                    new_user.save()

            messages.success(request, f"User '{new_user.username}' berhasil ditambahkan.")
            return redirect('core:manage_user')

        elif action == 'edit':
            edit_user_id = request.POST.get('user_id')
            edit_user = get_object_or_404(User, pk=edit_user_id)

            if user.role not in ['HEAD', 'ADMIN'] and edit_user != user:
                messages.error(request, "Anda hanya bisa mengedit akun sendiri.")
                return redirect('core:manage_user')

            nama_lengkap = request.POST.get('nama')
            email = request.POST.get('email')
            password = request.POST.get('password', None)
            role = request.POST.get('role') if user.role in ['HEAD', 'ADMIN'] else edit_user.role
            team_id = request.POST.get('team')

            nama_parts = nama_lengkap.split(' ', 1)
            edit_user.first_name = nama_parts[0]
            edit_user.last_name = nama_parts[1] if len(nama_parts) > 1 else ''

            # Validasi email
            if edit_user.email != email and User.objects.filter(email=email).exists():
                messages.error(request, f"Email '{email}' sudah terdaftar.")
                return redirect('core:manage_user')
            edit_user.email = email
            edit_user.username = email.split('@')[0]

            if password:
                edit_user.set_password(password)

            # Update tim & role hanya untuk HEAD/ADMIN
            if user.role in ['HEAD', 'ADMIN']:
                if role in ['CSR', 'SUP'] and team_id:
                    edit_user.team = team_id
                edit_user.role = role

            # Update supervisor otomatis jika CSR
            if edit_user.role == 'CSR' and edit_user.team:
                supervisor_obj = User.objects.filter(role='SUP', team=edit_user.team).first()
                edit_user.supervisor = supervisor_obj

            edit_user.save()
            messages.success(request, f"User '{edit_user.username}' berhasil diperbarui.")
            return redirect('core:manage_user')

        elif action == 'delete':
            if user.role not in ['HEAD', 'ADMIN']:
                messages.error(request, "Anda tidak memiliki izin untuk menghapus user.")
                return redirect('core:manage_user')

            delete_user_id = request.POST.get('user_id')
            delete_user = get_object_or_404(User, pk=delete_user_id)

            if delete_user == user:
                messages.error(request, "Anda tidak bisa menghapus akun sendiri.")
                return redirect('core:manage_user')

            delete_user.delete()
            messages.success(request, "User berhasil dihapus.")
            return redirect('core:manage_user')

    context = {
        'users': users,
        'supervisors': supervisors,
        'teams': teams,  # dikirim ke template
        'team_choices': TEAM_CHOICES
    }
    return render(request, 'core/manageuser.html', context)


@login_required
def export_data_view(request):
    """
    View untuk menampilkan halaman laporan dan ekspor data.
    """
    user = request.user
    kegiatan_list = ProgramCSR.objects.all() # Default untuk Admin & Head CSR

    # Filter data berdasarkan role
    if user.role == 'CSR':
        # CSR Staff tidak punya akses ke halaman ini sesuai spesifikasi
        return redirect('core:dashboard')
    elif user.role == 'SUP': # Supervisor
        # Filter kegiatan dari CSR Staff yang diawasi oleh supervisor ini
        team_csr_users = user.team_members.all()
        kegiatan_list = ProgramCSR.objects.filter(karyawan__in=team_csr_users)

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

@login_required
def edit_kegiatan_view(request, pk):
    """
    View untuk mengedit kegiatan yang sudah ada.
    """
    kegiatan = get_object_or_404(ProgramCSR, pk=pk)
    user = request.user

    # Pembatasan akses edit
    # Admin bisa edit semua.
    # CSR Staff hanya bisa edit miliknya jika status masih 'pending'.
    can_edit = (
        user.role == 'ADMIN' or
        # Head CSR tidak lagi bisa edit, mereka hanya approve.
        (user.role == 'CSR' and user in kegiatan.karyawan.all() and kegiatan.status == 'pending')
    )
    if not can_edit:
        messages.error(request, "Anda tidak memiliki izin untuk mengedit kegiatan ini.")
        return redirect('core:list_kegiatan')

    if request.method == 'POST':
        kegiatan.nama_kegiatan = request.POST.get('nama_kegiatan')
        kegiatan.tanggal = request.POST.get('tanggal')
        kegiatan.lokasi = request.POST.get('lokasi')
        kegiatan.kategori = request.POST.get('kategori')
        kegiatan.deskripsi = request.POST.get('deskripsi')
        kegiatan.anggaran = request.POST.get('anggaran')
        kegiatan.status = request.POST.get('status')

        # Update karyawan yang terlibat
        karyawan_ids = request.POST.getlist('karyawan')
        kegiatan.karyawan.set(karyawan_ids)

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

@login_required
def approve_kegiatan_view(request, pk):
    """
    View sederhana untuk Head CSR menyetujui kegiatan.
    Hanya menangani GET request dari link.
    """
    # Pastikan hanya Head CSR yang bisa mengakses
    if request.user.role != 'HEAD':
        messages.error(request, "Anda tidak memiliki izin untuk melakukan aksi ini.")
        return redirect('core:list_kegiatan')

    kegiatan = get_object_or_404(ProgramCSR, pk=pk)

    # Ubah status jika masih 'pending'
    if kegiatan.status == 'pending':
        kegiatan.status = 'in_progress'
        kegiatan.save()
        messages.success(request, f"Kegiatan '{kegiatan.nama_kegiatan}' telah disetujui.")
    else:
        messages.warning(request, f"Kegiatan '{kegiatan.nama_kegiatan}' tidak lagi dalam status pending.")

    # Arahkan kembali ke halaman daftar kegiatan
    return redirect('core:list_kegiatan')


@login_required
def update_kegiatan_status_view(request, pk):
    """
    View khusus untuk mengubah status kegiatan (Approve oleh Head, Complete oleh CSR).
    """
    if request.method != 'POST':
        # Jika bukan POST, kembalikan error JSON karena frontend mengharapkan JSON
        return JsonResponse({
            'status': 'error',
            'message': 'Metode tidak diizinkan. Harap gunakan POST.'
        }, status=405)

    kegiatan = get_object_or_404(ProgramCSR.objects.prefetch_related('karyawan'), pk=pk)
    user = request.user
    new_status = request.POST.get('new_status')

    # Logika persetujuan oleh Supervisor
    if user.role == 'SUP' and kegiatan.status == 'pending' and new_status == 'approved_by_spv':
        # Pastikan supervisor ini adalah atasan dari pembuat kegiatan
        penanggung_jawab = kegiatan.penanggung_jawab
        if penanggung_jawab and penanggung_jawab.supervisor == user:
            kegiatan.status = 'approved_by_spv'
            kegiatan.save()
            return JsonResponse({
                'status': 'success',
                'message': f"Kegiatan '{kegiatan.nama_kegiatan}' telah disetujui oleh Supervisor.",
                'kegiatan_data': _get_kegiatan_details_dict(kegiatan)
            })
        else:
            return JsonResponse({'status': 'error', 'message': 'Anda bukan supervisor dari tim yang mengerjakan kegiatan ini.'}, status=403)

    # Logika persetujuan oleh Head CSR (dari approved_by_spv ke in_progress)
    elif user.role == 'HEAD' and kegiatan.status == 'approved_by_spv' and new_status == 'in_progress':
        kegiatan.status = 'in_progress'
        kegiatan.save()
        return JsonResponse({
            'status': 'success',
            'message': f"Kegiatan '{kegiatan.nama_kegiatan}' telah disetujui dan sekarang sedang berjalan.",
            'kegiatan_data': _get_kegiatan_details_dict(kegiatan)
        })
    
    # Logika penyelesaian oleh CSR Staff atau Supervisor
    elif kegiatan.status == 'in_progress' and new_status == 'completed':
        penanggung_jawab = kegiatan.penanggung_jawab
        can_complete = (
            (user.role == 'CSR' and user in kegiatan.karyawan.all()) or
            (user.role == 'SUP' and penanggung_jawab and penanggung_jawab.supervisor == user)
        )
        if not can_complete:
            return JsonResponse({'status': 'error', 'message': 'Anda tidak memiliki izin untuk menyelesaikan kegiatan ini.'}, status=403)

        kegiatan.status = 'completed'
        kegiatan.save()
        return JsonResponse({
            'status': 'success',
            'message': f"Kegiatan '{kegiatan.nama_kegiatan}' telah ditandai selesai.",
            'kegiatan_data': _get_kegiatan_details_dict(kegiatan)
        })

    # Logika oleh Admin (bisa mengubah ke status apa pun)
    elif user.role == 'ADMIN' and new_status in [s[0] for s in ProgramCSR.STATUS_CHOICES]:
        kegiatan.status = new_status
        kegiatan.save()
        return JsonResponse({
            'status': 'success',
            'message': f"Status kegiatan '{kegiatan.nama_kegiatan}' diubah menjadi '{kegiatan.get_status_display()}'.",
            'kegiatan_data': _get_kegiatan_details_dict(kegiatan)
        })

    else:
        return JsonResponse({'status': 'error', 'message': 'Anda tidak memiliki izin untuk mengubah status ini.'}, status=403)

def _get_kegiatan_details_dict(kegiatan):
    """
    Helper function to serialize kegiatan details into a dictionary.
    This avoids code duplication between get_kegiatan_detail_json and update_kegiatan_status_view.
    """
    dokumen_list = [{'id': doc.id, 'name': os.path.basename(doc.file.name), 'url': doc.file.url} for doc in kegiatan.dokumen.all()]
    gallery_list = [{'id': img.id, 'url': img.image.url, 'name': os.path.basename(img.image.name), 'is_utama': img.is_utama} for img in kegiatan.foto.all()]

    evaluasi_qs = kegiatan.evaluasi.all()
    evaluasi_data = None
    if evaluasi_qs.exists():
        first_eval = evaluasi_qs.first()
        evaluasi_data = {
            'skor': first_eval.skor,
            'catatan': first_eval.catatan,
            'evaluator': first_eval.evaluator.get_full_name() if first_eval.evaluator else '',
        }


    karyawan_ids = list(kegiatan.karyawan.values_list('id', flat=True))
    karyawan_list = [{'id': k.id, 'nama': k.get_full_name() or k.username} for k in kegiatan.karyawan.all()]
    penanggung_jawab_data = {'id': kegiatan.penanggung_jawab.id, 'nama': kegiatan.penanggung_jawab.get_full_name() or kegiatan.penanggung_jawab.username} if kegiatan.penanggung_jawab else None
    team_display = kegiatan.karyawan.first().get_team_display() if kegiatan.karyawan.exists() else 'N/A'

    return {
        'pk': kegiatan.pk,
        'nama_kegiatan': kegiatan.nama_kegiatan,
        'status_class': kegiatan.status,
        'status_display': kegiatan.get_status_display(),
        'kategori_display': kegiatan.get_kategori_display(),
        'deskripsi': kegiatan.deskripsi,
        'tanggal': kegiatan.tanggal.strftime('%d %b %Y'),
        'lokasi': kegiatan.lokasi,
        'anggaran': f"Rp {intcomma(int(kegiatan.anggaran))}",
        'dokumen': dokumen_list,
        'gallery': gallery_list,
        'evaluasi': evaluasi_data,
        'karyawan_ids': karyawan_ids,
        'karyawan_list': karyawan_list,
        'penanggung_jawab': penanggung_jawab_data,
        'team_display': team_display,
    }

@login_required
def get_kegiatan_detail_json(request, pk):
    """
    Mengembalikan detail lengkap kegiatan dalam format JSON.
    """
    # Gunakan select_related untuk mengambil data evaluasi terkait dalam satu query
    kegiatan = get_object_or_404(
        ProgramCSR.objects.prefetch_related('evaluasi', 'dokumen', 'karyawan'),
        pk=pk
    )

    data = _get_kegiatan_details_dict(kegiatan)
    # Tambahkan data spesifik untuk form edit
    data['kategori_value'] = kegiatan.kategori
    return JsonResponse(data)

@login_required
def delete_kegiatan_view(request, pk):
    """
    View untuk menghapus kegiatan.
    """
    kegiatan = get_object_or_404(ProgramCSR, pk=pk)
    user = request.user

    # Hanya Admin yang bisa menghapus
    if user.role != 'ADMIN':
        messages.error(request, "Anda tidak memiliki izin untuk menghapus kegiatan.")
        return redirect('core:list_kegiatan')

    if request.method == 'POST':
        kegiatan.delete()
        return redirect('core:list_kegiatan')
    
    # Jika diakses via GET, bisa tampilkan halaman konfirmasi (opsional)
    # Untuk saat ini, kita asumsikan hanya POST yang diizinkan.
    return redirect('core:list_kegiatan')

@login_required
@require_POST
def approve_activity(request, pk):
    try:
        activity = get_object_or_404(Activity, pk=pk)

        # TODO: lakukan pengecekan izin sesuai role (supervisor/head/admin)
        # contoh:
        # if not request.user.has_perm('activities.can_approve'):
        #     return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)

        # set status sesuai logika role atau endpoint terpisah
        activity.status = 'approved'  # sesuaikan value dengan model Anda
        activity.approved_by = request.user
        activity.approved_at = timezone.now()
        activity.save()

        data = {
            'id': activity.id,
            'title': activity.title,
            'status': activity.get_status_display() if hasattr(activity, 'get_status_display') else activity.status,
            'approved_by': activity.approved_by.get_full_name() if activity.approved_by else '',
            'approved_at': activity.approved_at.isoformat() if getattr(activity, 'approved_at', None) else '',
            # tambahkan field lain yg perlu di-update di UI
        }
        return JsonResponse({'success': True, 'activity': data})
    except Exception as exc:
        return JsonResponse({'success': False, 'error': str(exc)}, status=400)


@login_required
@require_GET
def activity_detail_json(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    data = {
        'id': activity.id,
        'title': activity.title,
        'description': activity.description if hasattr(activity, 'description') else '',
        'status': activity.get_status_display() if hasattr(activity, 'get_status_display') else activity.status,
        'approved_by': activity.approved_by.get_full_name() if activity.approved_by else '',
        'approved_at': activity.approved_at.isoformat() if getattr(activity, 'approved_at', None) else '',
        # tambahkan field yang detail panel butuhkan
    }
    return JsonResponse({'success': True, 'activity': data})

# --- Views for PDF Export ---
from decimal import Decimal
from django.http import FileResponse, HttpResponseBadRequest
from django.template.loader import render_to_string

def _parse_date(value: str):
    """Helper function to parse date string."""
    return datetime.strptime(value, "%Y-%m-%d").date()

def _report_title(code: str) -> str:
    """Helper function to get report title from code."""
    return {
        "kegiatan": "Laporan Kegiatan",
        "anggaran": "Laporan Anggaran",
        "evaluasi": "Laporan Evaluasi",
    }.get(code, "Laporan Kegiatan")

@require_GET
def categories_json(request):
    """Provides category choices for the export dialog dropdown."""
    # Mengambil choices dari model ProgramCSR
    kategori_choices = ProgramCSR.KATEGORI_CHOICES
    data = [
        {"id": choice[0], "name": choice[1]}
        for choice in kategori_choices
    ]
    return JsonResponse(data, safe=False)

@require_GET
def export_pdf(request):
    """
    Main endpoint to generate PDF reports.
    Query: ?report=kegiatan|anggaran|evaluasi&start=YYYY-MM-DD&end=YYYY-MM-DD&category=<id?>
    """
    report = request.GET.get("report", "kegiatan").lower()
    start  = request.GET.get("start")
    end    = request.GET.get("end")
    cat_id = request.GET.get("category")

    if not start or not end:
        return HttpResponseBadRequest("Parameter 'start' & 'end' wajib diisi (YYYY-MM-DD)")

    start_date = _parse_date(start)
    end_date   = _parse_date(end)

    # Menggunakan model ProgramCSR yang sudah ada
    qs = ProgramCSR.objects.filter(tanggal__gte=start_date, tanggal__lte=end_date)
    
    kategori_nama = "Semua Kategori"
    if cat_id:
        qs = qs.filter(kategori=cat_id)
        kategori_nama = dict(ProgramCSR.KATEGORI_CHOICES).get(cat_id, cat_id)

    summary = {}
    table_headers = []
    table_rows = []

    if report == "kegiatan":
        # Definisikan field yang akan diambil
        fields_to_display = ["nama_kegiatan", "tanggal", "kategori", "anggaran_sum", "outcome_avg"]
        # Buat header yang rapi dari nama field
        table_headers = [field.replace('_', ' ').title() for field in fields_to_display]

        summary = {
            "total_kegiatan": qs.count(),
            "total_anggaran": qs.aggregate(total=Sum("anggaran"))["total"] or Decimal(0),
            "rata_outcome": qs.aggregate(avg=Avg("evaluasi__skor"))["avg"] or 0.0,
        }
        table_rows = qs.annotate(
            anggaran_sum=Sum("anggaran"),
            outcome_avg=Avg("evaluasi__skor")
        ).values(*fields_to_display).order_by("tanggal")

    # ... (logika untuk report 'anggaran' dan 'evaluasi' bisa ditambahkan di sini jika perlu) ...

    context = {
        "title": _report_title(report),
        "report_code": report,
        "start_date": start_date,
        "end_date": end_date,
        "kategori": kategori_nama,
        "summary": summary,
        "headers": table_headers,
        "rows": table_rows,
    }

    # Render HTML to PDF using WeasyPrint
    html = render_to_string("core/report1_pdf.html", context)
    try:
        from weasyprint import HTML, CSS
        pdf_bytes = HTML(string=html, base_url=request.build_absolute_uri("/")).write_pdf(
            stylesheets=[CSS(string="@page { size: A4; margin: 18mm; }")]
        )
        filename = f"{report}_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.pdf"
        return FileResponse(
            pdf_bytes, as_attachment=True, filename=filename, content_type="application/pdf"
        )
    except (ImportError, Exception) as e:
        # Fallback to HTML for debugging if WeasyPrint is not installed or fails
        return FileResponse(
            html.encode("utf-8"), as_attachment=False, filename="preview.html", content_type="text/html; charset=utf-8"
        )
