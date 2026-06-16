from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
# Les vues héritant d'APIView utilisent EcheanceSerializer directement dans les responses
from django.utils import timezone
from .models import Echeance, Paiement
from .serializers import EcheanceSerializer, PaiementSerializer


class IsAgentOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.is_agent or request.user.is_admin)


class EcheanceListAPIView(generics.ListAPIView):
    """Liste des échéances."""
    serializer_class = EcheanceSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        user = self.request.user
        if user.is_admin or user.is_agent:
            qs = Echeance.objects.all()
            statut = self.request.query_params.get('statut')
            if statut:
                qs = qs.filter(statut=statut)
            return qs
        return Echeance.objects.filter(demande__client=user)

    @extend_schema(
        summary="Lister les échéances",
        tags=["Remboursements"],
        parameters=[
            OpenApiParameter('statut', OpenApiTypes.STR, description="Filtrer par statut",
                             enum=['EN_ATTENTE', 'PAYEE', 'EN_RETARD'])
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class EcheanceDetailAPIView(generics.RetrieveAPIView):
    """Détail d'une échéance."""
    serializer_class = EcheanceSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        user = self.request.user
        if user.is_admin or user.is_agent:
            return Echeance.objects.all()
        return Echeance.objects.filter(demande__client=user)

    @extend_schema(summary="Détail d'une échéance", tags=["Remboursements"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PaiementCreateAPIView(generics.CreateAPIView):
    """Enregistrer un paiement (agent/admin)."""
    serializer_class = PaiementSerializer
    permission_classes = (IsAgentOrAdmin,)

    @extend_schema(summary="Enregistrer un paiement", tags=["Remboursements"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class EcheancesEnRetardAPIView(APIView):
    """Échéances en retard (J+1 et plus)."""
    permission_classes = (IsAgentOrAdmin,)

    @extend_schema(summary="Échéances en retard", tags=["Remboursements"],
                   responses=EcheanceSerializer(many=True))
    def get(self, request):
        today = timezone.localdate()
        en_retard = Echeance.objects.filter(
            statut='EN_ATTENTE',
            date_echeance__lt=today
        ).order_by('date_echeance')
        # Marquer automatiquement comme EN_RETARD
        en_retard.update(statut='EN_RETARD')
        serializer = EcheanceSerializer(en_retard, many=True)
        return Response(serializer.data)


class ProchainesEcheancesAPIView(APIView):
    """Échéances à venir dans les 3 prochains jours."""
    permission_classes = (IsAgentOrAdmin,)

    @extend_schema(summary="Échéances à venir (J-3)", tags=["Remboursements"],
                   responses=EcheanceSerializer(many=True))
    def get(self, request):
        from datetime import timedelta
        today = timezone.localdate()
        dans_3_jours = today + timedelta(days=3)
        prochaines = Echeance.objects.filter(
            statut='EN_ATTENTE',
            date_echeance__range=(today, dans_3_jours)
        ).order_by('date_echeance')
        serializer = EcheanceSerializer(prochaines, many=True)
        return Response(serializer.data)
