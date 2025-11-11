from django.contrib import admin
from .models import User, ProgramCSR, DokumenCSR, FotoCSR, Notifikasi, EvaluasiOutcome

# Register your models here.
admin.site.register(User)
admin.site.register(ProgramCSR)
admin.site.register(DokumenCSR)
admin.site.register(FotoCSR)
admin.site.register(Notifikasi)
admin.site.register(EvaluasiOutcome)
