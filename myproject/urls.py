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
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
