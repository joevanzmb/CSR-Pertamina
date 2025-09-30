# d:\kuliah\Gawe\ProjekCSR\myproject\core\urls.py
from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'), # Mengarahkan halaman utama ke dashboard
    path('kegiatan/', views.list_kegiatan_view, name='list_kegiatan'),
    path('login/', views.login_view, name='login'), # URL untuk halaman login
]
