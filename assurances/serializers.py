from rest_framework import serializers
from .models import ProduitAssurance, Souscription


class ProduitAssuranceSerializer(serializers.ModelSerializer):
    type_label = serializers.CharField(source='get_type_assurance_display', read_only=True)

    class Meta:
        model = ProduitAssurance
        fields = (
            'id', 'nom', 'type_assurance', 'type_label',
            'description', 'prime_mensuelle', 'capital_garanti', 'actif',
        )


class SouscriptionSerializer(serializers.ModelSerializer):
    produit_detail  = ProduitAssuranceSerializer(source='produit', read_only=True)
    client_nom      = serializers.CharField(source='client.get_full_name', read_only=True)
    statut_label    = serializers.CharField(source='get_statut_display', read_only=True)
    jours_restants  = serializers.IntegerField(read_only=True)
    expire_bientot  = serializers.BooleanField(read_only=True)

    class Meta:
        model = Souscription
        fields = (
            'id', 'client', 'client_nom', 'produit', 'produit_detail',
            'statut', 'statut_label', 'date_debut', 'date_fin',
            'jours_restants', 'expire_bientot', 'cree_le',
        )
        read_only_fields = ('id', 'client', 'statut', 'date_fin', 'cree_le')

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return super().create(validated_data)
