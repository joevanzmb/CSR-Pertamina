# d:\kuliah\Gawe\ProjekCSR\myproject\core\urls.py
from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'), # Mengarahkan halaman utama ke dashboard
    path('kegiatan/', views.list_kegiatan_view, name='list_kegiatan'),
    path('login/', views.login_view, name='login'), # URL untuk halaman login
    path('evaluasi-outcome/', views.eval_outcome_view, name='eval_outcome'),
    path('manage-user/', views.manage_user_view, name='manage_user'), # URL untuk manajemen user
    path('export/', views.export_data_view, name='export_data'), # URL untuk laporan & ekspor, tambahkan koma di sini
]
