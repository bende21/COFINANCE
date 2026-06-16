from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class DemandeCrédit(models.Model):
    class Statut(models.TextChoices):
        SOUMISE = 'SOUMISE', 'Soumise'
        EN_ANALYSE = 'EN_ANALYSE', 'En analyse'
        APPROUVEE = 'APPROUVEE', 'Approuvée'
        DECAISSEE = 'DECAISSEE', 'Décaissée'
        REJETEE = 'REJETEE', 'Rejetée'

    class Periodicite(models.TextChoices):
        HEBDOMADAIRE = 'HEBDOMADAIRE', 'Hebdomadaire'
        MENSUEL = 'MENSUEL', 'Mensuel'

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='demandes_credit',
    )
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='dossiers_traites',
    )
    montant_demande = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    duree_mois = models.PositiveIntegerField()
    periodicite = models.CharField(
        max_length=15,
        choices=Periodicite.choices,
        default=Periodicite.MENSUEL,
    )
    objet = models.TextField()
    statut = models.CharField(
        max_length=15,
        choices=Statut.choices,
        default=Statut.SOUMISE,
    )
    score_eligibilite = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
    )
    taux_interet = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=2.5,
        help_text="Taux mensuel en %",
    )
    piece_justificative = models.FileField(
        upload_to='credits/pieces/',
        null=True,
        blank=True,
    )
    commentaire_agent = models.TextField(blank=True)
    cree_le = models.DateTimeField(auto_now_add=True)
    mis_a_jour_le = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-cree_le']
        verbose_name = "Demande de crédit"
        verbose_name_plural = "Demandes de crédit"

    def __str__(self):
        return f"Crédit #{self.id} — {self.client} — {self.statut}"

    def calculer_score(self):
        """Score d'éligibilité simplifié sur 100."""
        score = 50
        if self.client.credits_rembourses_count() > 0:
            score += 20
        if self.montant_demande <= 500_000:
            score += 15
        if self.duree_mois <= 12:
            score += 15
        self.score_eligibilite = score
        self.save(update_fields=['score_eligibilite'])
        return score
