from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter, inline_serializer
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers as drf_serializers
from .models import ProduitAssurance, Souscription
from .serializers import ProduitAssuranceSerializer, SouscriptionSerializer


class IsAgentOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.is_agent or request.user.is_admin)


class ProduitAssuranceListAPIView(generics.ListAPIView):
    """Catalogue des produits d'assurance actifs."""
    serializer_class = ProduitAssuranceSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        user = self.request.user
        if user.is_admin or user.is_agent:
            return ProduitAssurance.objects.all()
        return ProduitAssurance.objects.filter(actif=True)

    @extend_schema(summary="Lister les produits d'assurance", tags=["Assurances"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class ProduitAssuranceDetailAPIView(generics.RetrieveAPIView):
    """Détail d'un produit d'assurance."""
    serializer_class = ProduitAssuranceSerializer
    permission_classes = (permissions.IsAuthenticated,)
    queryset = ProduitAssurance.objects.filter(actif=True)

    @extend_schema(summary="Détail d'un produit d'assurance", tags=["Assurances"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class SouscriptionListCreateAPIView(generics.ListCreateAPIView):
    """Liste et création de souscriptions."""
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = SouscriptionSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_admin or user.is_agent:
            qs = Souscription.objects.all()
            statut = self.request.query_params.get('statut')
            if statut:
                qs = qs.filter(statut=statut)
            return qs
        return Souscription.objects.filter(client=user)

    @extend_schema(
        summary="Lister les souscriptions",
        tags=["Assurances"],
        parameters=[
            OpenApiParameter('statut', OpenApiTypes.STR, description="Filtrer par statut",
                             enum=['ACTIVE', 'EXPIREE', 'RESILIEE'])
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(summary="Souscrire à un produit d'assurance", tags=["Assurances"])
    def post(self, request, *args, **kwargs):
        if not request.user.is_client:
            return Response({'detail': 'Seuls les clients peuvent souscrire.'},
                            status=status.HTTP_403_FORBIDDEN)
        return super().post(request, *args, **kwargs)


class SouscriptionDetailAPIView(generics.RetrieveAPIView):
    """Détail d'une souscription."""
    serializer_class = SouscriptionSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        user = self.request.user
        if user.is_admin or user.is_agent:
            return Souscription.objects.all()
        return Souscription.objects.filter(client=user)

    @extend_schema(summary="Détail d'une souscription", tags=["Assurances"])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class AssurancesExpirantAPIView(APIView):
    """Souscriptions expirant dans les 15 prochains jours."""
    permission_classes = (IsAgentOrAdmin,)

    @extend_schema(summary="Assurances expirant bientôt (J-15)", tags=["Assurances"],
                   responses=SouscriptionSerializer(many=True))
    def get(self, request):
        actives = Souscription.objects.filter(statut='ACTIVE')
        expirant = [s for s in actives if s.expire_bientot]
        serializer = SouscriptionSerializer(expirant, many=True)
        return Response(serializer.data)


class ResilierSouscriptionAPIView(APIView):
    """Résilier une souscription (admin uniquement)."""
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(
        summary="Résilier une souscription", tags=["Assurances"],
        responses=inline_serializer('ResilierResponse', fields={
            'detail': drf_serializers.CharField(),
        })
    )
    def post(self, request, pk):
        if not request.user.is_admin:
            return Response({'detail': 'Accès réservé aux administrateurs.'},
                            status=status.HTTP_403_FORBIDDEN)
        try:
            souscription = Souscription.objects.get(pk=pk)
        except Souscription.DoesNotExist:
            return Response({'detail': 'Souscription introuvable.'}, status=status.HTTP_404_NOT_FOUND)
        souscription.statut = 'RESILIEE'
        souscription.save(update_fields=['statut'])
        return Response({'detail': 'Souscription résiliée avec succès.'})
