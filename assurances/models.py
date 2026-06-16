from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


class ProduitAssurance(models.Model):
    class Type(models.TextChoices):
        VIE = 'VIE', 'Assurance vie'
        DECES_INVALIDITE = 'DECES_INVALIDITE', 'Décès-Invalidité'

    nom = models.CharField(max_length=150)
    type_assurance = models.CharField(max_length=20, choices=Type.choices)
    description = models.TextField()
    prime_mensuelle = models.DecimalField(max_digits=10, decimal_places=2)
    capital_garanti = models.DecimalField(max_digits=12, decimal_places=2)
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Produit d'assurance"
        verbose_name_plural = "Produits d'assurance"

    def __str__(self):
        return f"{self.nom} ({self.get_type_assurance_display()})"


class Souscription(models.Model):
    class Statut(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        EXPIREE = 'EXPIREE', 'Expirée'
        RESILIEE = 'RESILIEE', 'Résiliée'

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='souscriptions',
    )
    produit = models.ForeignKey(
        ProduitAssurance,
        on_delete=models.PROTECT,
        related_name='souscriptions',
    )
    statut = models.CharField(
        max_length=10,
        choices=Statut.choices,
        default=Statut.ACTIVE,
    )
    date_debut = models.DateField(default=timezone.localdate)
    date_fin = models.DateField()
    notification_envoyee = models.BooleanField(default=False)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_debut']
        verbose_name = "Souscription"

    def save(self, *args, **kwargs):
        if not self.date_fin:
            self.date_fin = self.date_debut + timedelta(days=365)
        super().save(*args, **kwargs)

    @property
    def jours_restants(self):
        delta = self.date_fin - timezone.localdate()
        return delta.days

    @property
    def expire_bientot(self):
        return 0 <= self.jours_restants <= 15

    def __str__(self):
        return f"Souscription #{self.id} — {self.client} — {self.produit.nom}"
