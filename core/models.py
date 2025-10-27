from django.db import models
from django.contrib.auth.models import AbstractUser

TEAM_CHOICES = [
    ('A', 'Tim A'),
    ('B', 'Tim B'),
    ('C', 'Tim C'),
    # Anda bisa menambahkan tim lain di sini di masa depan
]

class User(AbstractUser):
    ROLE_CHOICES = [
        ('CSR', 'CSR Staff'),
        ('SUP', 'Supervisor'),
        ('HEAD', 'Head CSR'),
        ('ADMIN', 'Admin'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='CSR')
    team = models.CharField(max_length=10, choices=TEAM_CHOICES, blank=True, null=True)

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
        ('sosial', 'Sosial'),
    ]

    EVALUATION_CHOICES = [
        ('marked', 'Marked'),
        ('unmarked', 'Unmarked'),
    ]

    penanggung_jawab = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='penanggung_jawab_kegiatan')
    nama_kegiatan = models.CharField(max_length=255)
    karyawan = models.ManyToManyField(User, related_name="programs", blank=True, help_text="Semua staf yang terlibat, termasuk penanggung jawab.")
    tanggal = models.DateField()
    lokasi = models.CharField(max_length=200)
    kategori = models.CharField(max_length=50, choices=KATEGORI_CHOICES)
    deskripsi = models.TextField()
    anggaran = models.DecimalField(max_digits=12, decimal_places=2)
    outcome = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    evaluation_status = models.CharField(max_length=10, choices=EVALUATION_CHOICES, default='unmarked')

    def __str__(self):
        return self.nama_kegiatan

    @property
    def jumlah_dokumen(self):
        return self.dokumen.count()

    @property
    def jumlah_foto(self):
        return self.foto.count()

    @property
    def gambar_utama(self):
        # Mengambil gambar utama dari galeri foto terkait
        return self.foto.filter(is_utama=True).first()


class DokumenCSR(models.Model):
    program = models.ForeignKey(ProgramCSR, on_delete=models.CASCADE, related_name="dokumen")
    file = models.FileField(upload_to="dokumen/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dokumen {self.program.id} - {self.file.name}"
    
class FotoCSR(models.Model):
    program = models.ForeignKey(ProgramCSR, on_delete=models.CASCADE, related_name="foto")
    image = models.ImageField(upload_to="foto/")
    is_utama = models.BooleanField(default=False)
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
