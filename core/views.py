# d:\kuliah\Gawe\ProjekCSR\myproject\core\views.py
from django.shortcuts import render

def dashboard(request):
    """
    View untuk menampilkan halaman dashboard.
    """
    # Di sini Anda bisa menambahkan logika untuk mengambil data dari database
    # dan mengirimkannya ke template. Untuk saat ini, kita hanya render template.
    context = {} 
    return render(request, 'core/dashboard.html', context)
