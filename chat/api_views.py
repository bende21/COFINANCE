from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers as drf_serializers
from .models import Conversation, Message
from .serializers import ConversationSerializer, ConversationListSerializer, MessageSerializer


class IsAgentOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.is_agent or request.user.is_admin)


class ConversationListCreateAPIView(generics.ListCreateAPIView):
    """Liste et création de conversations."""
    permission_classes = (permissions.IsAuthenticated,)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ConversationListSerializer
        return ConversationSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_admin or user.is_agent:
            qs = Conversation.objects.all()
            statut = self.request.query_params.get('statut')
            if statut:
                qs = qs.filter(statut=statut)
            return qs
        return Conversation.objects.filter(client=user)

    @extend_schema(
        summary="Lister les conversations",
        tags=["Chat"],
        parameters=[
            OpenApiParameter('statut', OpenApiTypes.STR,
                             enum=['OUVERTE', 'EN_COURS', 'FERMEE'])
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(summary="Ouvrir une conversation", tags=["Chat"])
    def post(self, request, *args, **kwargs):
        if not request.user.is_client:
            return Response({'detail': 'Seuls les clients peuvent ouvrir une conversation.'},
                            status=status.HTTP_403_FORBIDDEN)
        return super().post(request, *args, **kwargs)


class ConversationDetailAPIView(generics.RetrieveAPIView):
    """Détail d'une conversation avec ses messages."""
    serializer_class = ConversationSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        user = self.request.user
        if user.is_admin or user.is_agent:
            return Conversation.objects.all()
        return Conversation.objects.filter(client=user)

    @extend_schema(summary="Détail d'une conversation", tags=["Chat"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class MessageCreateAPIView(generics.CreateAPIView):
    """Envoyer un message dans une conversation."""
    serializer_class = MessageSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Message.objects.all()

    def perform_create(self, serializer):
        serializer.save()

    @extend_schema(summary="Envoyer un message", tags=["Chat"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class AssignerAgentAPIView(APIView):
    """Assigner un agent à une conversation (admin)."""
    permission_classes = (IsAgentOrAdmin,)

    @extend_schema(summary="Assigner un agent à une conversation", tags=["Chat"],
                   responses=ConversationSerializer)
    def patch(self, request, pk):
        try:
            conversation = Conversation.objects.get(pk=pk)
        except Conversation.DoesNotExist:
            return Response({'detail': 'Conversation introuvable.'}, status=status.HTTP_404_NOT_FOUND)

        agent_id = request.data.get('agent_id')
        if not agent_id:
            # Auto-assigner l'agent connecté
            conversation.agent = request.user
        else:
            from users.models import User
            try:
                agent = User.objects.get(pk=agent_id, role='AGENT')
                conversation.agent = agent
            except User.DoesNotExist:
                return Response({'detail': 'Agent introuvable.'}, status=status.HTTP_404_NOT_FOUND)

        conversation.statut = 'EN_COURS'
        conversation.save(update_fields=['agent', 'statut'])
        return Response(ConversationSerializer(conversation).data)


class FermerConversationAPIView(APIView):
    """Fermer une conversation (agent/admin)."""
    permission_classes = (IsAgentOrAdmin,)

    @extend_schema(
        summary="Fermer une conversation", tags=["Chat"],
        responses=inline_serializer('FermerResponse', fields={
            'detail': drf_serializers.CharField(),
        })
    )
    def post(self, request, pk):
        try:
            conversation = Conversation.objects.get(pk=pk)
        except Conversation.DoesNotExist:
            return Response({'detail': 'Conversation introuvable.'}, status=status.HTTP_404_NOT_FOUND)
        conversation.statut = 'FERMEE'
        conversation.save(update_fields=['statut'])
        return Response({'detail': 'Conversation fermée.'})
