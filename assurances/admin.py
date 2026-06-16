from django.contrib import admin
from .models import ProduitAssurance, Souscription


@admin.register(ProduitAssurance)
class ProduitAssuranceAdmin(admin.ModelAdmin):
    list_display = ('nom', 'type_assurance', 'prime_mensuelle', 'capital_garanti', 'actif')
    list_filter = ('type_assurance', 'actif')
    search_fields = ('nom',)


@admin.register(Souscription)
class SouscriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'produit', 'statut', 'date_debut', 'date_fin', 'jours_restants')
    list_filter = ('statut', 'produit')
    search_fields = ('client__username', 'client__email')
    readonly_fields = ('cree_le',)
