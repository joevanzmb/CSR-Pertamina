from django.urls import path
from . import views

# app_name digunakan untuk namespacing URL, sangat direkomendasikan.
app_name = 'core'

# Variabel ini yang dicari oleh Django.
urlpatterns = [
    # Contoh: /app/ -> dashboard_view
    path('', views.dashboard_view, name='dashboard'),
    # Contoh: /app/kegiatan/ -> list_kegiatan_view
    path('kegiatan/', views.list_kegiatan_view, name='list_kegiatan'),
    # Contoh: /app/login/ -> login_view
    path('login/', views.login_view, name='login'),
    # Contoh: /app/dokumen/ -> docmanager_view
    path('dokumen/', views.docmanager_view, name='docmanager'),
    path('login/', views.login_view, name='login'), # URL untuk halaman login
    path('evaluasi-outcome/', views.eval_outcome_view, name='eval_outcome'),
    path('manage-user/', views.manage_user_view, name='manage_user'), # URL untuk manajemen user
    path('export/', views.export_data_view, name='export_data'), # URL untuk laporan & ekspor, tambahkan koma di sini
]