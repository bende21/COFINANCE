from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth import get_user_model
from .models import Echeance, Paiement
import uuid

User = get_user_model()


def _marquer_retards():
    """Passe en EN_RETARD toutes les échéances EN_ATTENTE dont la date est dépassée."""
    today = timezone.localdate()
    Echeance.objects.filter(statut='EN_ATTENTE', date_echeance__lt=today).update(statut='EN_RETARD')


@login_required
def liste_view(request):
    _marquer_retards()

    today = timezone.localdate()
    toutes = Echeance.objects.filter(
        demande__client=request.user
    ).select_related('demande').order_by('date_echeance')

    a_payer   = toutes.filter(date_echeance__lte=today).exclude(statut='PAYEE')
    prochaine = toutes.filter(statut='EN_ATTENTE', date_echeance__gt=today).first()
    historique = toutes.filter(statut='PAYEE')

    total_paye    = sum(e.montant_total for e in historique)
    total_restant = sum(e.montant_total for e in toutes.exclude(statut='PAYEE'))
    nb_retard     = a_payer.filter(statut='EN_RETARD').count()

    return render(request, 'remboursements/liste.html', {
        'a_payer':   a_payer,
        'prochaine': prochaine,
        'historique': historique,
        'stats': {
            'total_paye':    total_paye,
            'total_restant': total_restant,
            'nb_retard':     nb_retard,
            'total_echeances': toutes.count(),
            'payees':          historique.count(),
        },
    })


@login_required
def payer_view(request, echeance_id):
    """Le client enregistre son propre paiement."""
    echeance = get_object_or_404(Echeance, id=echeance_id, demande__client=request.user)

    if echeance.statut == 'PAYEE':
        messages.warning(request, f'L\'échéance #{echeance.numero} est déjà payée.')
        return redirect('remboursements:liste')

    if request.method == 'POST':
        montant_paye  = request.POST.get('montant_paye')
        mode_paiement = request.POST.get('mode_paiement', 'ORANGE_MONEY')

        today = timezone.localdate()
        reference_transaction = (
            f"TXN-{today.strftime('%Y%m%d')}-"
            f"{echeance.demande.id:04d}-"
            f"{uuid.uuid4().hex[:6].upper()}"
        )

        Paiement.objects.create(
            echeance=echeance,
            agent=None,
            montant_paye=montant_paye,
            mode_paiement=mode_paiement,
            reference_transaction=reference_transaction,
        )

        echeance.statut = 'PAYEE'
        echeance.save()

        from notifications.models import Notification
        Notification.objects.create(
            destinataire=request.user,
            type='REMBOURSEMENT',
            titre=f'Paiement confirmé — Échéance #{echeance.numero}',
            message=(
                f'Votre paiement de {echeance.montant_total:,.0f} FCFA '
                f'(échéance #{echeance.numero}, crédit #{echeance.demande.id}) '
                f'a été enregistré. Référence : {reference_transaction}'
            ),
        )

        messages.success(
            request,
            f'Paiement confirmé — Réf. {reference_transaction}'
        )
        return redirect('remboursements:liste')

    return render(request, 'remboursements/payer.html', {
        'echeance': echeance,
        'modes':    Paiement._meta.get_field('mode_paiement').choices,
    })


@login_required
def gestion_view(request):
    """Vue agent/admin : cards par client."""
    if not (request.user.is_agent or request.user.is_admin):
        return redirect('dashboard')

    _marquer_retards()

    search = request.GET.get('q', '').strip()

    clients_qs = User.objects.filter(
        role='CLIENT',
        demandes_credit__echeances__isnull=False,
    ).distinct().order_by('last_name', 'first_name')

    if search:
        clients_qs = clients_qs.filter(
            first_name__icontains=search
        ) | User.objects.filter(
            role='CLIENT',
            demandes_credit__echeances__isnull=False,
            last_name__icontains=search,
        ).distinct()

    clients_data = []
    for client in clients_qs:
        echeances = Echeance.objects.filter(demande__client=client)
        nb_payees   = echeances.filter(statut='PAYEE').count()
        nb_retard   = echeances.filter(statut='EN_RETARD').count()
        nb_attente  = echeances.filter(statut='EN_ATTENTE').count()
        nb_total    = echeances.count()
        restant     = sum(e.montant_total for e in echeances.exclude(statut='PAYEE'))
        nb_credits  = client.demandes_credit.count()
        clients_data.append({
            'client':     client,
            'nb_total':   nb_total,
            'nb_payees':  nb_payees,
            'nb_retard':  nb_retard,
            'nb_attente': nb_attente,
            'nb_credits': nb_credits,
            'restant':    restant,
        })

    stats = {
        'en_attente': Echeance.objects.filter(statut='EN_ATTENTE').count(),
        'payees':     Echeance.objects.filter(statut='PAYEE').count(),
        'en_retard':  Echeance.objects.filter(statut='EN_RETARD').count(),
    }

    return render(request, 'remboursements/gestion.html', {
        'clients_data': clients_data,
        'stats':        stats,
        'search':       search,
    })


@login_required
def client_remboursements_view(request, client_id):
    """Vue agent/admin : détail des échéances d'un client."""
    if not (request.user.is_agent or request.user.is_admin):
        return redirect('dashboard')

    _marquer_retards()

    client = get_object_or_404(User, id=client_id, role='CLIENT')
    today  = timezone.localdate()

    toutes = Echeance.objects.filter(
        demande__client=client
    ).select_related('demande').order_by('date_echeance')

    a_payer   = toutes.filter(date_echeance__lte=today).exclude(statut='PAYEE')
    prochaine = toutes.filter(statut='EN_ATTENTE', date_echeance__gt=today).first()
    historique = toutes.filter(statut='PAYEE')

    total_paye    = sum(e.montant_total for e in historique)
    total_restant = sum(e.montant_total for e in toutes.exclude(statut='PAYEE'))
    nb_retard     = a_payer.filter(statut='EN_RETARD').count()

    return render(request, 'remboursements/client_detail.html', {
        'client':    client,
        'a_payer':   a_payer,
        'prochaine': prochaine,
        'historique': historique,
        'stats': {
            'total_paye':      total_paye,
            'total_restant':   total_restant,
            'nb_retard':       nb_retard,
            'total_echeances': toutes.count(),
            'payees':          historique.count(),
        },
    })
