from django.contrib import admin
from .models import Echeance, Paiement


@admin.register(Echeance)
class EcheanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'demande', 'numero', 'date_echeance', 'montant_principal', 'montant_interet', 'penalite', 'statut')
    list_filter = ('statut',)
    search_fields = ('demande__id', 'demande__client__username')


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ('id', 'echeance', 'montant_paye', 'mode_paiement', 'agent', 'date_paiement')
    list_filter = ('mode_paiement',)
    search_fields = ('reference_transaction', 'echeance__demande__client__username')
