from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CLIENT = 'CLIENT', 'Client'
        AGENT = 'AGENT', 'Agent de terrain'
        ADMIN = 'ADMIN', 'Administrateur'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.CLIENT,
    )
    telephone = models.CharField(max_length=20, blank=True)
    region = models.CharField(max_length=100, blank=True)
    date_naissance = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"

    @property
    def is_client(self):
        return self.role == self.Role.CLIENT

    @property
    def is_agent(self):
        return self.role == self.Role.AGENT

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    def credits_rembourses_count(self):
        """Nombre de crédits entièrement remboursés (toutes échéances payées)."""
        from credits.models import DemandeCrédit
        total = 0
        for credit in self.demandes_credit.filter(statut='DECAISSEE'):
            if credit.echeances.exists() and not credit.echeances.exclude(statut='PAYEE').exists():
                total += 1
        return total
