from rest_framework import serializers
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    auteur_nom = serializers.CharField(source='auteur.get_full_name', read_only=True)

    class Meta:
        model = Message
        fields = ('id', 'conversation', 'auteur', 'auteur_nom', 'contenu', 'horodatage', 'lu')
        read_only_fields = ('id', 'auteur', 'horodatage')

    def create(self, validated_data):
        validated_data['auteur'] = self.context['request'].user
        return super().create(validated_data)


class ConversationSerializer(serializers.ModelSerializer):
    client_nom  = serializers.CharField(source='client.get_full_name', read_only=True)
    agent_nom   = serializers.CharField(source='agent.get_full_name',  read_only=True)
    statut_label = serializers.CharField(source='get_statut_display',  read_only=True)
    messages    = MessageSerializer(many=True, read_only=True)
    nb_messages = serializers.IntegerField(source='messages.count', read_only=True)

    class Meta:
        model = Conversation
        fields = (
            'id', 'client', 'client_nom', 'agent', 'agent_nom',
            'sujet', 'statut', 'statut_label', 'nb_messages',
            'messages', 'cree_le', 'mis_a_jour_le',
        )
        read_only_fields = ('id', 'client', 'agent', 'statut', 'cree_le', 'mis_a_jour_le')

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return super().create(validated_data)


class ConversationListSerializer(serializers.ModelSerializer):
    """Version légère pour les listes (sans messages)."""
    client_nom   = serializers.CharField(source='client.get_full_name', read_only=True)
    agent_nom    = serializers.CharField(source='agent.get_full_name',  read_only=True)
    statut_label = serializers.CharField(source='get_statut_display',   read_only=True)
    nb_messages  = serializers.IntegerField(source='messages.count',    read_only=True)

    class Meta:
        model = Conversation
        fields = (
            'id', 'client', 'client_nom', 'agent', 'agent_nom',
            'sujet', 'statut', 'statut_label', 'nb_messages',
            'cree_le', 'mis_a_jour_le',
        )
