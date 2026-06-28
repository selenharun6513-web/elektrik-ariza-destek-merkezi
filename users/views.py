from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm, CustomAuthenticationForm, ArizaBildirimiForm, ArizaDurumGuncellemeForm
from .models import ArizaBildirimi

# Create your views here.

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'users/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Giriş yapılamadı. Lütfen bilgilerinizi kontrol edin.')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'users/login.html', {'form': form})

@login_required
def user_logout(request):
    logout(request)
    # Login sayfasına yönlendir ve önbelleği temizle
    response = redirect('login')
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response

@login_required
def profile(request):
    return render(request, 'users/profile.html')

@login_required
def ariza_bildirimi_olustur(request):
    if request.method == 'POST':
        form = ArizaBildirimiForm(request.POST, kullanici=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Arıza bildiriminiz başarıyla gönderildi. En kısa sürede incelenecektir.')
            return redirect('ariza_bildirimi_listesi')
    else:
        form = ArizaBildirimiForm(kullanici=request.user)
    
    return render(request, 'users/ariza_bildirimi.html', {'form': form})

@login_required
def ariza_bildirimi_listesi(request):
    if request.user.is_superuser:
        # Teknik ekip (Süper kullanıcı) tüm bildirimleri görebilir
        ariza_bildirimleri = ArizaBildirimi.objects.all()
    elif request.user.is_staff:
        # Yöneticiler onay bekleyen, onaylanmış ve giderilmiş bildirimleri görür
        ariza_bildirimleri = ArizaBildirimi.objects.filter(
            durum__in=['yonetici_onayi_bekliyor', 'onaylandi', 'ariza_giderildi']
        )
    else:
        # Normal kullanıcı sadece kendi bildirimlerini görür
        ariza_bildirimleri = ArizaBildirimi.objects.filter(kullanici=request.user)
    
    return render(request, 'users/ariza_bildirimi_listesi.html', {
        'ariza_bildirimleri': ariza_bildirimleri
    })

@login_required
def ariza_bildirimi_detay(request, pk):
    ariza = get_object_or_404(ArizaBildirimi, pk=pk)
    
    # Sadece yöneticiler, teknik ekip ya da bildirim sahibi bu sayfayı görebilir
    if not (request.user.is_staff or request.user.is_superuser) and ariza.kullanici != request.user:
        messages.error(request, 'Bu sayfaya erişim izniniz yok.')
        return redirect('ariza_bildirimi_listesi')
    
    # Bildirimi okundu olarak işaretle
    if not ariza.okundu:
        ariza.okundu = True
        ariza.save()
    
    # Durum güncelleme formu
    if request.method == 'POST':
        form = ArizaDurumGuncellemeForm(request.POST, instance=ariza)
        if form.is_valid():
            new_status = form.cleaned_data['durum']
            
            # Teknik ekip durum güncellemesi
            if request.user.is_superuser:
                if new_status == 'ariza_giderildi':
                    ariza.durum = 'yonetici_onayi_bekliyor'
                    ariza.save()
                    messages.success(request, 'Arıza durumu güncellendi ve yönetici onayına gönderildi.')
                else:
                    form.save()
                    messages.success(request, 'Arıza durumu başarıyla güncellendi.')
            
            # Yönetici onayı
            elif request.user.is_staff:
                if ariza.durum == 'yonetici_onayi_bekliyor' and new_status == 'onaylandi':
                    ariza.durum = 'onaylandi'
                    ariza.save()
                    messages.success(request, 'Arıza bildirimini onayladınız.')
                elif ariza.durum == 'ariza_giderildi':
                    messages.info(request, 'Bu bildirim zaten arıza giderildi durumunda.')
                else:
                    form.save()
                    messages.success(request, 'Durum başarıyla güncellendi.')
            
            return redirect('ariza_bildirimi_listesi')
    else:
        # Teknik ekip için durum seçenekleri
        if request.user.is_superuser:
            form = ArizaDurumGuncellemeForm(instance=ariza)
            form.fields['durum'].choices = [
                ('bekleniyor', 'Bekleniyor'),
                ('saha_calismasi_baslatildi', 'Saha Çalışması Başlatıldı'),
                ('ariza_giderildi', 'Arıza Giderildi'),
            ]
        # Yönetici için durum seçenekleri
        elif request.user.is_staff and ariza.durum == 'yonetici_onayi_bekliyor':
            form = ArizaDurumGuncellemeForm(instance=ariza)
            form.fields['durum'].choices = [
                ('onaylandi', 'Onaylandı'),
            ]
        else:
            form = None
    
    return render(request, 'users/ariza_bildirimi_detay.html', {'ariza': ariza, 'form': form})
