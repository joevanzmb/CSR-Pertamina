# d:\kuliah\Gawe\ProjekCSR\myproject\myproject\urls.py
from django.contrib import admin
from django.urls import path, include # Pastikan 'include' di-import
from django.views.generic.base import RedirectView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('app/', include('core.urls')), # Ubah ini agar tidak konflik
    path('', RedirectView.as_view(url='/app/login/', permanent=False)), # Arahkan ke halaman login
]

if settings.DEBUG:
    # Tambahkan baris ini untuk menyajikan file media yang diunggah pengguna
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
