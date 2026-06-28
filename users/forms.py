from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, ArizaBildirimi
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from django.contrib.auth import password_validation

class CustomUserCreationForm(UserCreationForm):
    first_name = forms.CharField(required=True, label='Ad', error_messages={'required': 'Ad alanı zorunludur.'})
    last_name = forms.CharField(required=True, label='Soyad', error_messages={'required': 'Soyad alanı zorunludur.'})
    
    # Telefon için validator ekle: Sadece rakam ve tam 11 karakter olmalı
    phone_regex = RegexValidator(
        regex=r'^[0-9]{11}$',
        message="Telefon numarası 11 haneli olmalı ve sadece rakam içermelidir."
    )
    phone_number = forms.CharField(
        required=True,
        label='Telefon',
        validators=[phone_regex],
        widget=forms.TextInput(attrs={
            'type': 'tel',
            'pattern': '[0-9]{11}',
            'maxlength': '11',
            'minlength': '11',
            'oninput': "this.value = this.value.replace(/[^0-9]/g, '')",
            'title': "Telefon numarası 11 haneli olmalı ve sadece rakam içermelidir."
        }),
        error_messages={'required': 'Telefon numarası alanı zorunludur.'}
    )
    
    email = forms.EmailField(
        required=True,
        label='E-posta',
        widget=forms.EmailInput(),
        error_messages={
            'required': 'E-posta alanı zorunludur.',
            'invalid': 'Geçerli bir e-posta adresi giriniz.'
        }
    )
    
    password1 = forms.CharField(
        label='Şifre',
        widget=forms.PasswordInput,
        required=True,
        error_messages={'required': 'Şifre alanı zorunludur.'},
        help_text='İstediğiniz şifreyi oluşturabilirsiniz.'
    )
    password2 = forms.CharField(
        label='Şifre (Tekrar)',
        widget=forms.PasswordInput,
        required=True,
        error_messages={'required': 'Şifre tekrar alanı zorunludur.'},
        help_text='Yukarıda girdiğiniz şifreyi tekrar giriniz.'
    )

    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'phone_number', 'email', 'password1', 'password2')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
            field.widget.attrs['placeholder'] = field.label
        
        # Kullanıcı adı alanını kaldırıp e-posta ile otomatik doldur
        if 'username' in self.fields:
            del self.fields['username']
        
        # Şifre doğrulamasını kaldır
        self.fields['password1'].validators = []
        self.fields['password1'].help_text = 'İstediğiniz şifreyi oluşturabilirsiniz.'
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not '@' in email or not '.' in email:
            raise ValidationError("Geçerli bir e-posta adresi giriniz. E-posta adresi '@' ve '.' içermelidir.")
        return email
    
    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise ValidationError("Şifreler birbiri ile eşleşmiyor.")
        return password2
    
    def _post_clean(self):
        super(UserCreationForm, self)._post_clean()
        # Bu metodu override ederek Django'nun şifre doğrulamasını devre dışı bırakıyoruz
        
    def save(self, commit=True):
        user = super(UserCreationForm, self).save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        # E-posta adresi kullanıcı adı olarak kullanılacak
        user.username = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label='E-posta',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'E-posta'
        }),
        error_messages={
            'required': 'E-posta alanı zorunludur.',
            'invalid': 'Geçerli bir e-posta adresi giriniz.'
        }
    )
    password = forms.CharField(
        label='Şifre', 
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Şifre'
        }),
        error_messages={'required': 'Şifre alanı zorunludur.'}
    )
    
    error_messages = {
        'invalid_login': _('Girmiş olduğunuz e-posta veya şifre hatalı. Lütfen tekrar deneyiniz.'),
        'inactive': _('Bu hesap aktif değil.'),
    }

    class Meta:
        model = CustomUser
        fields = ('username', 'password')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Form alanlarının initial değerlerini temizle
        self.fields['username'].initial = ''
        self.fields['password'].initial = ''
        
        # Form alanlarının önbelleğini temizle
        for field in self.fields.values():
            field.widget.attrs['autocomplete'] = 'new-password'

class ArizaBildirimiForm(forms.ModelForm):
    email = forms.EmailField(
        required=True,
        label='E-posta',
        widget=forms.EmailInput(),
        error_messages={
            'required': 'E-posta alanı zorunludur.',
            'invalid': 'Geçerli bir e-posta adresi giriniz.'
        }
    )
    
    aciklama = forms.CharField(
        required=True,
        label='Arıza Açıklaması',
        widget=forms.Textarea(attrs={'rows': 5}),
        error_messages={
            'required': 'Arıza açıklaması zorunludur.'
        }
    )
    
    class Meta:
        model = ArizaBildirimi
        fields = ('email', 'aciklama')
        
    def __init__(self, *args, **kwargs):
        self.kullanici = kwargs.pop('kullanici', None)
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
            field.widget.attrs['placeholder'] = field.label
            
        # Kullanıcının e-posta adresini otomatik doldur
        if self.kullanici:
            self.fields['email'].initial = self.kullanici.email
            
    def save(self, commit=True):
        bildirim = super().save(commit=False)
        bildirim.kullanici = self.kullanici
        if commit:
            bildirim.save()
        return bildirim 

class ArizaDurumGuncellemeForm(forms.ModelForm):
    durum = forms.ChoiceField(
        choices=ArizaBildirimi.DURUM_SECENEKLERI,
        label='Durum',
        widget=forms.Select(),
        error_messages={
            'required': 'Durum seçimi zorunludur.'
        }
    )
    
    class Meta:
        model = ArizaBildirimi
        fields = ('durum',)
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control' 