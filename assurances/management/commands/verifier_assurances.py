from django.core.management.base import BaseCommand
from django.utils import timezone
from assurances.models import Souscription
from notifications.models import Notification


class Command(BaseCommand):
    help = "Envoie les notifications d'expiration et passe les souscriptions expirées en EXPIREE."

    def handle(self, *args, **options):
        today = timezone.localdate()
        notifiees = 0
        expirees  = 0

        # ── 1. Souscriptions expirées (date_fin < aujourd'hui) ──────────────
        qs_expirees = Souscription.objects.filter(
            statut='ACTIVE',
            date_fin__lt=today,
        )
        for s in qs_expirees:
            s.statut = 'EXPIREE'
            s.save(update_fields=['statut'])
            Notification.objects.create(
                destinataire=s.client,
                type='ASSURANCE',
                titre=f'Assurance expirée — {s.produit.nom}',
                message=(
                    f'Votre souscription à « {s.produit.nom} » (#{s.id}) a expiré le '
                    f'{s.date_fin.strftime("%d/%m/%Y")}. '
                    f'Rendez-vous dans votre espace assurances pour renouveler votre couverture.'
                ),
            )
            expirees += 1

        # ── 2. Souscriptions expirant dans ≤ 15 jours (pas encore notifiées) ─
        qs_bientot = Souscription.objects.filter(
            statut='ACTIVE',
            notification_envoyee=False,
            date_fin__gte=today,
        )
        for s in qs_bientot:
            if s.expire_bientot:
                Notification.objects.create(
                    destinataire=s.client,
                    type='ASSURANCE',
                    titre=f'Votre assurance expire bientôt — {s.produit.nom}',
                    message=(
                        f'Votre souscription à « {s.produit.nom} » (#{s.id}) expire dans '
                        f'{s.jours_restants} jour{"s" if s.jours_restants > 1 else ""}, '
                        f'le {s.date_fin.strftime("%d/%m/%Y")}. '
                        f'Renouvelez-la dès maintenant depuis votre espace assurances.'
                    ),
                )
                s.notification_envoyee = True
                s.save(update_fields=['notification_envoyee'])
                notifiees += 1

        self.stdout.write(self.style.SUCCESS(
            f'Terminé — {expirees} souscription(s) expirée(s) mises à jour, '
            f'{notifiees} notification(s) d\'expiration envoyée(s).'
        ))
