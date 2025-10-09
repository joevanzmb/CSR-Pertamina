# d:\kuliah\Gawe\ProjekCSR\myproject\core\views.py
from django.shortcuts import render, redirect
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

def dashboard_view(request):
    """
    View untuk menampilkan halaman dashboard.
    """
    # Di sini Anda bisa menambahkan logika untuk mengambil data dari database
    # dan mengirimkannya ke template. Untuk saat ini, kita hanya render template.
    context = {} 
    return render(request, 'core/dashboard.html', context)

def list_kegiatan_view(request):
    """
    View untuk menampilkan halaman daftar kegiatan.
    """
    context = {}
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
    return render(request, 'core/docmanager.html')
def eval_outcome_view(request):
    """
    View untuk menampilkan halaman evaluasi outcome.
    """
    return render(request, 'core/evaloutcome.html')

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
    context = {}
    return render(request, 'core/export.html', context)
