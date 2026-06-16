from django.db import models
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


class Notification(models.Model):
    class Type(models.TextChoices):
        CREDIT = 'CREDIT', 'Crédit'
        REMBOURSEMENT = 'REMBOURSEMENT', 'Remboursement'
        ASSURANCE = 'ASSURANCE', 'Assurance'
        CHAT = 'CHAT', 'Chat'
        SUPPORT = 'SUPPORT', 'Support'
        SYSTEME = 'SYSTEME', 'Système'

    destinataire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    type = models.CharField(max_length=15, choices=Type.choices)
    titre = models.CharField(max_length=255)
    message = models.TextField()
    lu = models.BooleanField(default=False)
    cree_le = models.DateTimeField(auto_now_add=True)

    # Lien générique vers l'objet source (crédit, souscription, etc.)
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    object_id = models.PositiveIntegerField(null=True, blank=True)
    objet_source = GenericForeignKey('content_type', 'object_id')

    class Meta:
        ordering = ['-cree_le']
        verbose_name = "Notification"

    def __str__(self):
        return f"[{self.type}] {self.titre} → {self.destinataire}"
