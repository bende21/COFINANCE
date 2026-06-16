from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Notification


@login_required
def liste_view(request):
    notifications = Notification.objects.filter(
        destinataire=request.user
    ).order_by('-cree_le')
    # Marquer toutes comme lues
    notifications.filter(lu=False).update(lu=True)
    return render(request, 'notifications/liste.html', {
        'notifications': notifications,
    })


@login_required
def count_view(request):
    count = Notification.objects.filter(destinataire=request.user, lu=False).count()
    return JsonResponse({'count': count})
