from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers as drf_serializers
from .models import Notification
from .serializers import NotificationSerializer


class NotificationListAPIView(generics.ListAPIView):
    """Notifications de l'utilisateur connecté."""
    serializer_class = NotificationSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        qs = Notification.objects.filter(destinataire=self.request.user)
        non_lu = self.request.query_params.get('non_lu')
        if non_lu == '1':
            qs = qs.filter(lu=False)
        return qs.order_by('-cree_le')

    @extend_schema(summary="Mes notifications", tags=["Notifications"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class NotificationMarkReadAPIView(APIView):
    """Marquer une notification comme lue."""
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(summary="Marquer comme lue", tags=["Notifications"],
                   responses=NotificationSerializer)
    def patch(self, request, pk):
        try:
            notif = Notification.objects.get(pk=pk, destinataire=request.user)
        except Notification.DoesNotExist:
            return Response({'detail': 'Notification introuvable.'}, status=status.HTTP_404_NOT_FOUND)
        notif.lu = True
        notif.save(update_fields=['lu'])
        return Response(NotificationSerializer(notif).data)


class NotificationMarkAllReadAPIView(APIView):
    """Marquer toutes les notifications comme lues."""
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(
        summary="Tout marquer comme lu", tags=["Notifications"],
        responses=inline_serializer('MarkAllReadResponse', fields={
            'marked_read': drf_serializers.IntegerField(),
        })
    )
    def post(self, request):
        count = Notification.objects.filter(
            destinataire=request.user, lu=False
        ).update(lu=True)
        return Response({'marked_read': count})


class NotificationCountAPIView(APIView):
    """Nombre de notifications non lues."""
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(
        summary="Compteur de notifications non lues", tags=["Notifications"],
        responses=inline_serializer('NotifCountResponse', fields={
            'non_lues': drf_serializers.IntegerField(),
        })
    )
    def get(self, request):
        count = Notification.objects.filter(destinataire=request.user, lu=False).count()
        return Response({'non_lues': count})
