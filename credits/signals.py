from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import DemandeCrédit


@receiver(pre_save, sender=DemandeCrédit)
def capturer_ancien_statut(sender, instance, **kwargs):
    """Mémorise le statut avant sauvegarde pour détecter la transition."""
    if instance.pk:
        try:
            instance._ancien_statut = DemandeCrédit.objects.get(pk=instance.pk).statut
        except DemandeCrédit.DoesNotExist:
            instance._ancien_statut = None
    else:
        instance._ancien_statut = None


@receiver(post_save, sender=DemandeCrédit)
def notifier_transitions_credit(sender, instance, **kwargs):
    """Crée une notification à chaque changement de statut."""
    from notifications.models import Notification

    ancien = getattr(instance, '_ancien_statut', None)
    nouveau = instance.statut

    if ancien == nouveau or ancien is None:
        return

    montant = f"{instance.montant_demande:,.0f} FCFA"

    if ancien == 'SOUMISE' and nouveau == 'EN_ANALYSE':
        Notification.objects.create(
            destinataire=instance.client,
            type='CREDIT',
            titre='Dossier en cours d\'analyse',
            message=(
                f'Votre demande de crédit de {montant} (dossier #{instance.id}) '
                f'est en cours d\'analyse par un agent COFINANCE CI.'
            ),
        )

    elif ancien == 'EN_ANALYSE' and nouveau == 'APPROUVEE':
        Notification.objects.create(
            destinataire=instance.client,
            type='CREDIT',
            titre='Crédit approuvé',
            message=(
                f'Félicitations ! Votre demande de crédit de {montant} '
                f'(dossier #{instance.id}) a été approuvée. '
                f'Le décaissement sera effectué prochainement.'
            ),
        )

    elif ancien == 'EN_ANALYSE' and nouveau == 'REJETEE':
        Notification.objects.create(
            destinataire=instance.client,
            type='CREDIT',
            titre='Demande de crédit rejetée',
            message=(
                f'Votre demande de crédit de {montant} (dossier #{instance.id}) '
                f'n\'a pas pu être approuvée. '
                f'Contactez un agent pour plus d\'informations.'
            ),
        )

    elif ancien == 'APPROUVEE' and nouveau == 'DECAISSEE':
        from remboursements.utils import generer_echeancier
        nb = generer_echeancier(instance)
        Notification.objects.create(
            destinataire=instance.client,
            type='CREDIT',
            titre='Crédit décaissé — Échéancier disponible',
            message=(
                f'Votre crédit de {montant} a été décaissé. '
                f'{nb} échéances ont été générées. '
                f'Consultez votre espace remboursements.'
            ),
        )
