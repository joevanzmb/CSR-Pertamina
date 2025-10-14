from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOICES = [
        ('CSR', 'CSR Staff'),
        ('SUP', 'Supervisor'),
        ('HEAD', 'Head CSR'),
        ('ADMIN', 'Admin'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='CSR')

    # Relasi Supervisor -> CSR Staff
    supervisor = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='team_members',
        limit_choices_to={'role': 'SUP'}
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class ProgramCSR(models.Model):
    STATUS_CHOICES = [
        ('completed', 'Completed'),
        ('in_progress', 'In Progress'),
        ('pending', 'Pending'),
    ]

    KATEGORI_CHOICES = [
        ('pendidikan', 'Pendidikan'),
        ('lingkungan', 'Lingkungan'),
        ('kesehatan', 'Kesehatan'),
        ('ekonomi', 'Ekonomi'),
    ]

    nama_kegiatan = models.CharField(max_length=255, default="Kegiatan CSR")
    karyawan = models.ManyToManyField(User, related_name="programs", limit_choices_to={'role': 'CSR'})
    tanggal = models.DateField()
    lokasi = models.CharField(max_length=200)
    kategori = models.CharField(max_length=50, choices=KATEGORI_CHOICES)
    deskripsi = models.TextField()
    anggaran = models.DecimalField(max_digits=12, decimal_places=2)
    outcome = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nama_kegiatan


class DokumenCSR(models.Model):
    program = models.ForeignKey(ProgramCSR, on_delete=models.CASCADE, related_name="dokumen")
    file = models.FileField(upload_to="dokumen/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dokumen {self.program.id} - {self.file.name}"
    
class FotoCSR(models.Model):
    program = models.ForeignKey(ProgramCSR, on_delete=models.CASCADE, related_name="foto")
    image = models.ImageField(upload_to="foto/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Foto {self.program.id} - {self.image.name}"

class Notifikasi(models.Model):
    penerima = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifikasi")
    pesan = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notif untuk {self.penerima.username}: {self.pesan[:30]}"


class EvaluasiOutcome(models.Model):
    program = models.OneToOneField(ProgramCSR, on_delete=models.CASCADE, related_name="evaluasi")
    evaluator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        limit_choices_to={'role': 'HEAD'}
    )
    catatan = models.TextField()
    skor = models.IntegerField(default=0) 
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.evaluator:
            return f"Evaluasi {self.program.id} oleh {self.evaluator.username}"
        return f"Evaluasi {self.program.id}"
