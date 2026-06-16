from django.contrib import admin
from .models import DemandeCrédit


@admin.register(DemandeCrédit)
class DemandeCréditAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'montant_demande', 'duree_mois', 'statut', 'score_eligibilite', 'cree_le')
    list_filter = ('statut', 'periodicite')
    search_fields = ('client__username', 'client__email', 'objet')
    readonly_fields = ('score_eligibilite', 'cree_le', 'mis_a_jour_le')
    ordering = ('-cree_le',)
