from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, ArizaBildirimi

class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'phone_number', 'is_staff', 'is_superuser')
    list_filter = ('is_staff', 'is_superuser', 'is_active')
    ordering = ('email',)
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email', 'phone_number')}),
        ('Permissions', {'fields': (
            'is_active', 
            ('is_staff', 'is_superuser'), 
            'groups', 
            'user_permissions'
        )}),
        ('Önemli Tarihler', {'fields': ('last_login', 'date_joined')}),
    )
    
    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        
        # Custom field labels for better understanding
        fieldsets = list(fieldsets)
        for i, (name, options) in enumerate(fieldsets):
            if name == 'Permissions':
                options = dict(options)
                help_texts = {
                    'is_superuser': 'Bu kullanıcıyı Teknik Ekip olarak atar.',
                    'is_staff': 'Bu kullanıcıyı Yönetici olarak atar.'
                }
                options['description'] = '<b>Yönetici:</b> Arıza bildirimlerini onaylayabilir.<br><b>Teknik Ekip:</b> Sahada çalışır ve arıza giderme işlemlerini yapar.'
                fieldsets[i] = (name, options)
        
        return fieldsets

class ArizaBildirimiAdmin(admin.ModelAdmin):
    list_display = ('kullanici', 'email', 'durum', 'olusturulma_tarihi', 'guncelleme_tarihi')
    list_filter = ('durum', 'olusturulma_tarihi')
    search_fields = ('email', 'aciklama')
    readonly_fields = ('olusturulma_tarihi', 'guncelleme_tarihi')
    list_editable = ('durum',)
    
    fieldsets = (
        ('Kullanıcı Bilgileri', {'fields': ('kullanici', 'email')}),
        ('Arıza Bilgileri', {'fields': ('aciklama', 'durum')}),
        ('Tarih Bilgileri', {'fields': ('olusturulma_tarihi', 'guncelleme_tarihi')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(ArizaBildirimi, ArizaBildirimiAdmin)
