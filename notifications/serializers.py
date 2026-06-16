from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    type_label = serializers.CharField(source='get_type_display', read_only=True)

    class Meta:
        model = Notification
        fields = ('id', 'type', 'type_label', 'titre', 'message', 'lu', 'cree_le')
        read_only_fields = ('id', 'type', 'titre', 'message', 'cree_le')
