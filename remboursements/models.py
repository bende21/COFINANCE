from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class Echeance(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE = 'EN_ATTENTE', 'En attente'
        PAYEE = 'PAYEE', 'Payée'
        EN_RETARD = 'EN_RETARD', 'En retard'

    demande = models.ForeignKey(
        'credits.DemandeCrédit',
        on_delete=models.CASCADE,
        related_name='echeances',
    )
    numero = models.PositiveIntegerField()
    date_echeance = models.DateField()
    montant_principal = models.DecimalField(max_digits=12, decimal_places=2)
    montant_interet = models.DecimalField(max_digits=12, decimal_places=2)
    penalite = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    statut = models.CharField(
        max_length=12,
        choices=Statut.choices,
        default=Statut.EN_ATTENTE,
    )

    class Meta:
        ordering = ['numero']
        verbose_name = "Échéance"

    @property
    def montant_total(self):
        return self.montant_principal + self.montant_interet + self.penalite

    def __str__(self):
        return f"Échéance #{self.numero} — Crédit #{self.demande_id} — {self.statut}"


class Paiement(models.Model):
    echeance = models.ForeignKey(
        Echeance,
        on_delete=models.CASCADE,
        related_name='paiements',
    )
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='paiements_enregistres',
    )
    montant_paye = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    mode_paiement = models.CharField(
        max_length=50,
        default='Mobile Money',
        choices=[
            ('ORANGE_MONEY', 'Orange Money'),
            ('WAVE', 'Wave'),
            ('MTN_MOMO', 'MTN MoMo'),
            ('ESPECES', 'Espèces'),
        ],
    )
    reference_transaction = models.CharField(max_length=100, blank=True)
    date_paiement = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_paiement']
        verbose_name = "Paiement"

    def __str__(self):
        return f"Paiement {self.montant_paye} FCFA — Échéance #{self.echeance_id}"
