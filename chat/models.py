from django.db import models
from django.conf import settings


class Conversation(models.Model):
    class Statut(models.TextChoices):
        OUVERTE = 'OUVERTE', 'Ouverte'
        EN_COURS = 'EN_COURS', 'En cours'
        FERMEE = 'FERMEE', 'Fermée'

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversations_client',
    )
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='conversations_agent',
    )
    sujet = models.CharField(max_length=255, blank=True)
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.OUVERTE)
    cree_le = models.DateTimeField(auto_now_add=True)
    mis_a_jour_le = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-cree_le']

    def __str__(self):
        return f"Conversation #{self.id} — {self.client}"


class Message(models.Model):
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
    )
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='messages',
    )
    contenu = models.TextField()
    horodatage = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)

    class Meta:
        ordering = ['horodatage']

    def __str__(self):
        return f"Message #{self.id} par {self.auteur} dans conversation #{self.conversation_id}"
