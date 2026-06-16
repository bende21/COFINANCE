from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Souscription, ProduitAssurance


@login_required
def liste_view(request):
    souscriptions_actives = Souscription.objects.filter(
        client=request.user, statut='ACTIVE'
    ).select_related('produit').order_by('-date_debut')
    historique = Souscription.objects.filter(
        client=request.user, statut__in=['RESILIEE', 'EXPIREE']
    ).select_related('produit').order_by('-date_debut')
    produits = ProduitAssurance.objects.filter(actif=True)
    return render(request, 'assurances/liste.html', {
        'souscriptions': souscriptions_actives,
        'historique':    historique,
        'produits':      produits,
    })


@login_required
def souscrire_view(request, produit_id):
    produit = get_object_or_404(ProduitAssurance, id=produit_id, actif=True)
    if request.method == 'POST':
        Souscription.objects.create(
            client=request.user,
            produit=produit,
        )
        messages.success(request, f'Vous avez souscrit à « {produit.nom} » avec succès.')
        return redirect('assurances:liste')
    return render(request, 'assurances/confirmer_souscription.html', {'produit': produit})


@login_required
def resilier_view(request, souscription_id):
    souscription = get_object_or_404(
        Souscription, id=souscription_id, client=request.user, statut='ACTIVE'
    )
    if request.method == 'POST':
        souscription.statut = 'RESILIEE'
        souscription.date_fin = timezone.localdate()
        souscription.save(update_fields=['statut', 'date_fin'])

        from notifications.models import Notification
        Notification.objects.create(
            destinataire=request.user,
            type='ASSURANCE',
            titre=f'Résiliation confirmée — {souscription.produit.nom}',
            message=(
                f'Votre souscription à « {souscription.produit.nom} » (#{souscription.id}) '
                f'a été résiliée le {timezone.localdate().strftime("%d/%m/%Y")}. '
                f'Vous pouvez souscrire à nouveau depuis le catalogue.'
            ),
        )
        messages.success(request, f'Souscription « {souscription.produit.nom} » résiliée.')
        return redirect('assurances:liste')

    return render(request, 'assurances/confirmer_resiliation.html', {'souscription': souscription})
