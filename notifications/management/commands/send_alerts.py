"""
Management command : python manage.py send_alerts

À planifier en cron quotidien, ex. : 0 7 * * * python manage.py send_alerts

Traite trois types d'alertes :
  1. J-3  : échéances dans 3 jours → notifier le client
  2. J+1  : échéances non payées passées → marquer EN_RETARD + notifier
  3. J-15 : assurances qui expirent dans 15 jours → notifier le client
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from notifications.models import Notification
from remboursements.models import Echeance
from assurances.models import Souscription


class Command(BaseCommand):
    help = 'Envoie les alertes automatiques (J-3/J+1 remboursements, J-15 assurances)'

    def handle(self, *args, **options):
        today = timezone.localdate()
        total = 0

        # ── 1. Alertes J-3 (échéances dans exactement 3 jours) ────────────
        j3 = today + timedelta(days=3)
        echeances_j3 = Echeance.objects.filter(
            statut='EN_ATTENTE',
            date_echeance=j3,
        ).select_related('demande__client')

        for ech in echeances_j3:
            client = ech.demande.client
            # Éviter doublons (vérifier si notif J-3 déjà envoyée)
            deja = Notification.objects.filter(
                destinataire=client,
                type='REMBOURSEMENT',
                titre__startswith='Rappel J-3',
                message__contains=f'#{ech.id}',
            ).exists()
            if not deja:
                Notification.objects.create(
                    destinataire=client,
                    type='REMBOURSEMENT',
                    titre=f'Rappel J-3 — Échéance #{ech.numero} du {ech.date_echeance:%d/%m/%Y}',
                    message=(
                        f'Votre échéance n°{ech.numero} de {ech.montant_total:,.0f} FCFA '
                        f'est due dans 3 jours (le {ech.date_echeance:%d/%m/%Y}). '
                        f'Assurez-vous que votre compte Mobile Money est approvisionné. '
                        f'[ref:ech#{ech.id}]'
                    ),
                )
                total += 1
                self.stdout.write(f'  [J-3] Client {client.username} — Échéance #{ech.numero} le {ech.date_echeance}')

        # ── 2. Alertes J+1 (échéances non payées dépassées) ───────────────
        echeances_retard = Echeance.objects.filter(
            statut='EN_ATTENTE',
            date_echeance__lt=today,
        ).select_related('demande__client')

        for ech in echeances_retard:
            client = ech.demande.client
            jours_retard = (today - ech.date_echeance).days

            # Calcul pénalité : 2 % du montant total par jour de retard
            penalite = (ech.montant_total * 2 / 100 * jours_retard).quantize(
                __import__('decimal').Decimal('1')
            )
            ech.statut   = 'EN_RETARD'
            ech.penalite = penalite
            ech.save(update_fields=['statut', 'penalite'])

            Notification.objects.get_or_create(
                destinataire=client,
                type='REMBOURSEMENT',
                titre=f'Échéance en retard — #{ech.numero} ({jours_retard}j)',
                defaults={
                    'message': (
                        f'Votre échéance n°{ech.numero} prévue le {ech.date_echeance:%d/%m/%Y} '
                        f'est en retard de {jours_retard} jour(s). '
                        f'Une pénalité de {penalite:,.0f} FCFA a été appliquée. '
                        f'Montant total dû : {ech.montant_total:,.0f} FCFA.'
                    )
                }
            )
            total += 1
            self.stdout.write(
                self.style.WARNING(
                    f'  [J+{jours_retard}] Client {client.username} — Échéance #{ech.numero} EN RETARD'
                )
            )

        # ── 3. Alertes J-15 (assurances expirant dans 15 jours) ───────────
        j15 = today + timedelta(days=15)
        souscriptions_j15 = Souscription.objects.filter(
            statut='ACTIVE',
            date_fin=j15,
        ).select_related('client', 'produit')

        for sous in souscriptions_j15:
            client = sous.client
            deja = Notification.objects.filter(
                destinataire=client,
                type='ASSURANCE',
                titre__startswith='Renouvellement J-15',
                message__contains=f'#{sous.id}',
            ).exists()
            if not deja:
                Notification.objects.create(
                    destinataire=client,
                    type='ASSURANCE',
                    titre=f'Renouvellement J-15 — {sous.produit.nom}',
                    message=(
                        f'Votre assurance "{sous.produit.nom}" expire le {sous.date_fin:%d/%m/%Y} '
                        f'(dans 15 jours). Renouvelez dès maintenant pour maintenir votre couverture. '
                        f'[ref:sous#{sous.id}]'
                    ),
                )
                total += 1
                self.stdout.write(
                    self.style.WARNING(
                        f'  [J-15] Client {client.username} — Assurance "{sous.produit.nom}" expire le {sous.date_fin}'
                    )
                )

        self.stdout.write(self.style.SUCCESS(f'\nOK - {total} alerte(s) generee(s)'))
