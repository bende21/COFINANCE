from rest_framework import serializers
from .models import Echeance, Paiement


class PaiementSerializer(serializers.ModelSerializer):
    agent_nom = serializers.CharField(source='agent.get_full_name', read_only=True)

    class Meta:
        model = Paiement
        fields = (
            'id', 'echeance', 'agent', 'agent_nom', 'montant_paye',
            'mode_paiement', 'reference_transaction', 'date_paiement',
        )
        read_only_fields = ('id', 'agent', 'date_paiement')

    def create(self, validated_data):
        validated_data['agent'] = self.context['request'].user
        paiement = super().create(validated_data)
        # Marquer l'échéance comme payée
        echeance = paiement.echeance
        echeance.statut = 'PAYEE'
        echeance.save(update_fields=['statut'])
        return paiement


class EcheanceSerializer(serializers.ModelSerializer):
    paiements    = PaiementSerializer(many=True, read_only=True)
    montant_total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    statut_label  = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = Echeance
        fields = (
            'id', 'demande', 'numero', 'date_echeance',
            'montant_principal', 'montant_interet', 'penalite',
            'montant_total', 'statut', 'statut_label', 'paiements',
        )
        read_only_fields = ('id', 'montant_total')
