# d:\kuliah\Gawe\ProjekCSR\myproject\myproject\urls.py
from django.contrib import admin
from django.urls import path, include # Pastikan 'include' di-import
from django.views.generic.base import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('app/', include('core.urls')), # Ubah ini agar tidak konflik
    path('', RedirectView.as_view(url='/app/login/', permanent=False)), # Arahkan ke halaman login
]
