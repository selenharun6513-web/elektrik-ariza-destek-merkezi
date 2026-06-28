from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator

# Create your models here.

class CustomUser(AbstractUser):
    is_staff = models.BooleanField(default=False, verbose_name="Yönetici")
    
    # Telefon numarası validator
    phone_regex = RegexValidator(
        regex=r'^[0-9]{11}$',
        message="Telefon numarası 11 haneli olmalı ve sadece rakam içermelidir."
    )
    phone_number = models.CharField(
        max_length=11, 
        validators=[phone_regex],
        blank=True,
        verbose_name="Telefon Numarası",
        help_text="Telefon numarası 11 haneli olmalı ve sadece rakam içermelidir."
    )

    class Meta:
        ordering = ['email']
        verbose_name = "Kullanıcı"
        verbose_name_plural = "Kullanıcılar"

    def __str__(self):
        return self.email

class ArizaBildirimi(models.Model):
    DURUM_SECENEKLERI = [
        ('bekleniyor', 'Bekleniyor'),
        ('saha_calismasi_baslatildi', 'Saha Çalışması Başlatıldı'),
        ('ariza_giderildi', 'Arıza Giderildi'),
        ('yonetici_onayi_bekliyor', 'Yönetici Onayı Bekliyor'),
        ('onaylandi', 'Onaylandı'),
    ]
    
    kullanici = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="ariza_bildirimleri", verbose_name="Kullanıcı")
    email = models.EmailField(verbose_name="E-posta")
    aciklama = models.TextField(verbose_name="Arıza Açıklaması")
    durum = models.CharField(max_length=30, choices=DURUM_SECENEKLERI, default='bekleniyor', verbose_name="Durum")
    olusturulma_tarihi = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturulma Tarihi")
    guncelleme_tarihi = models.DateTimeField(auto_now=True, verbose_name="Güncelleme Tarihi")
    okundu = models.BooleanField(default=False, verbose_name="Okundu")
    
    class Meta:
        ordering = ['-olusturulma_tarihi']
        verbose_name = "Arıza Bildirimi"
        verbose_name_plural = "Arıza Bildirimleri"
    
    def __str__(self):
        return f"{self.kullanici.email} - {self.get_durum_display()}"
