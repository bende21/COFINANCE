"""
URL configuration for cofci project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect


def dashboard_view(request):
    if not request.user.is_authenticated:
        return redirect('users:login')

    user = request.user

    if user.is_admin or user.is_agent:
        from credits.models import DemandeCrédit
        from assurances.models import Souscription, ProduitAssurance
        from chat.models import Conversation
        from remboursements.models import Echeance
        from users.models import User

        credits_qs = DemandeCrédit.objects.all()
        context = {
            'stats': {
                'demandes_en_attente':  credits_qs.filter(statut='SOUMISE').count(),
                'souscriptions_actives': Souscription.objects.filter(statut='ACTIVE').count(),
                'chats_ouverts':        Conversation.objects.filter(statut='OUVERTE').count(),
                'nb_soumise':           credits_qs.filter(statut='SOUMISE').count(),
                'nb_en_analyse':        credits_qs.filter(statut='EN_ANALYSE').count(),
                'nb_approuvee':         credits_qs.filter(statut='APPROUVEE').count(),
                'nb_decaissee':         credits_qs.filter(statut='DECAISSEE').count(),
                'nb_rejetee':           credits_qs.filter(statut='REJETEE').count(),
                # Stats admin uniquement
                'total_clients':        User.objects.filter(role='CLIENT').count(),
                'total_agents':         User.objects.filter(role='AGENT').count(),
                'echeances_retard':     Echeance.objects.filter(statut='EN_RETARD').count(),
                'nb_produits':          ProduitAssurance.objects.filter(actif=True).count(),
            },
            'derniers_credits':        credits_qs.order_by('-cree_le')[:5],
            'conversations_ouvertes':  Conversation.objects.filter(statut='OUVERTE')[:5],
            'assurances_a_renouveler': [
                s for s in Souscription.objects.filter(statut='ACTIVE') if s.expire_bientot
            ][:5],
        }
        return render(request, 'dashboard_admin.html', context)

    # Vue client
    from credits.models import DemandeCrédit
    from remboursements.models import Echeance
    from assurances.models import Souscription
    from django.utils import timezone

    credits = DemandeCrédit.objects.filter(client=user).order_by('-cree_le')[:5]
    prochaine = Echeance.objects.filter(
        demande__client=user,
        statut='EN_ATTENTE',
        date_echeance__gte=timezone.localdate()
    ).order_by('date_echeance').first()

    context = {
        'stats': {
            'credits_actifs':   DemandeCrédit.objects.filter(client=user, statut='DECAISSEE').count(),
            'echeances_payees': Echeance.objects.filter(demande__client=user, statut='PAYEE').count(),
            'echeances_retard': Echeance.objects.filter(demande__client=user, statut='EN_RETARD').count(),
            'assurances_actives': Souscription.objects.filter(client=user, statut='ACTIVE').count(),
        },
        'credits': credits,
        'prochaine_echeance': prochaine,
        'souscriptions': Souscription.objects.filter(client=user, statut='ACTIVE')[:3],
    }
    return render(request, 'dashboard_client.html', context)


urlpatterns = [
    path('admin/',            admin.site.urls),
    path('',                  dashboard_view,             name='dashboard'),
    path('admin-dashboard/',  dashboard_view,             name='admin_dashboard'),
    path('accounts/',         include('users.urls')),
    path('credits/',          include('credits.urls')),
    path('remboursements/',   include('remboursements.urls')),
    path('assurances/',       include('assurances.urls')),
    path('notifications/',    include('notifications.urls')),
    path('chat/',             include('chat.urls')),
    path('gestion/',          include('gestion.urls')),
    # API REST
    path('api/',              include('cofci.api_urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
