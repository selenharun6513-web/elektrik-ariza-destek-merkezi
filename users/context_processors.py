from .models import ArizaBildirimi

def okunmamis_bildirimler(request):
    if request.user.is_authenticated and request.user.is_staff:
        return {
            'okunmamis_bildirimler': ArizaBildirimi.objects.filter(okundu=False).count()
        }
    return {'okunmamis_bildirimler': 0} 