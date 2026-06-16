from rest_framework import serializers
from .models import DemandeCrédit


class DemandeCréditSerializer(serializers.ModelSerializer):
    client_nom = serializers.CharField(source='client.get_full_name', read_only=True)
    agent_nom  = serializers.CharField(source='agent.get_full_name',  read_only=True)
    statut_label = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = DemandeCrédit
        fields = (
            'id', 'client', 'client_nom', 'agent', 'agent_nom',
            'montant_demande', 'duree_mois', 'periodicite', 'objet',
            'statut', 'statut_label', 'score_eligibilite', 'taux_interet',
            'piece_justificative', 'commentaire_agent', 'cree_le', 'mis_a_jour_le',
        )
        read_only_fields = (
            'id', 'client', 'agent', 'statut', 'score_eligibilite',
            'cree_le', 'mis_a_jour_le',
        )


class DemandeCréditCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DemandeCrédit
        fields = ('montant_demande', 'duree_mois', 'periodicite', 'objet', 'piece_justificative')

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return super().create(validated_data)


class StatutUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DemandeCrédit
        fields = ('statut', 'commentaire_agent')
