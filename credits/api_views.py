from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers as drf_serializers
from .models import DemandeCrédit
from .serializers import DemandeCréditSerializer, DemandeCréditCreateSerializer, StatutUpdateSerializer


class IsAgentOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.is_agent or request.user.is_admin)


class DemandeCréditListCreateAPIView(generics.ListCreateAPIView):
    """Liste et création de demandes de crédit."""
    permission_classes = (permissions.IsAuthenticated,)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return DemandeCréditCreateSerializer
        return DemandeCréditSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_admin or user.is_agent:
            qs = DemandeCrédit.objects.all()
            statut = self.request.query_params.get('statut')
            if statut:
                qs = qs.filter(statut=statut)
            return qs
        return DemandeCrédit.objects.filter(client=user)

    @extend_schema(
        summary="Lister les demandes de crédit",
        tags=["Crédits"],
        parameters=[
            OpenApiParameter('statut', OpenApiTypes.STR, description="Filtrer par statut",
                             enum=['SOUMISE', 'EN_ANALYSE', 'APPROUVEE', 'DECAISSEE', 'REJETEE'])
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(summary="Soumettre une demande de crédit", tags=["Crédits"])
    def post(self, request, *args, **kwargs):
        if not request.user.is_client:
            return Response({'detail': 'Seuls les clients peuvent soumettre une demande.'},
                            status=status.HTTP_403_FORBIDDEN)
        return super().post(request, *args, **kwargs)


class DemandeCréditDetailAPIView(generics.RetrieveAPIView):
    """Détail d'une demande de crédit."""
    serializer_class = DemandeCréditSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        user = self.request.user
        if user.is_admin or user.is_agent:
            return DemandeCrédit.objects.all()
        return DemandeCrédit.objects.filter(client=user)

    @extend_schema(summary="Détail d'une demande de crédit", tags=["Crédits"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class StatutUpdateAPIView(generics.UpdateAPIView):
    """Mise à jour du statut d'une demande (agent/admin)."""
    serializer_class = StatutUpdateSerializer
    permission_classes = (IsAgentOrAdmin,)
    queryset = DemandeCrédit.objects.all()
    http_method_names = ['patch']

    @extend_schema(summary="Mettre à jour le statut d'une demande", tags=["Crédits"])
    def patch(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(agent=request.user)
        instance.calculer_score()
        return Response(DemandeCréditSerializer(instance).data)


class ScoreAPIView(APIView):
    """Calculer le score d'éligibilité d'une demande."""
    permission_classes = (IsAgentOrAdmin,)

    @extend_schema(
        summary="Calculer le score d'éligibilité", tags=["Crédits"],
        responses=inline_serializer('ScoreResponse', fields={
            'score': drf_serializers.IntegerField(),
            'demande_id': drf_serializers.IntegerField(),
        })
    )
    def post(self, request, pk):
        try:
            demande = DemandeCrédit.objects.get(pk=pk)
        except DemandeCrédit.DoesNotExist:
            return Response({'detail': 'Demande introuvable.'}, status=status.HTTP_404_NOT_FOUND)
        score = demande.calculer_score()
        return Response({'score': score, 'demande_id': pk})
