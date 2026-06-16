from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, extend_schema_view
from .models import User
from .serializers import UserSerializer, RegisterSerializer, ProfilUpdateSerializer


class RegisterAPIView(generics.CreateAPIView):
    """Inscription d'un nouveau client."""
    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)

    @extend_schema(summary="Créer un compte client", tags=["Authentification"])
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user':    UserSerializer(user).data,
            'access':  str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_201_CREATED)


class MeAPIView(generics.RetrieveUpdateAPIView):
    """Profil de l'utilisateur connecté."""
    permission_classes = (permissions.IsAuthenticated,)

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return ProfilUpdateSerializer
        return UserSerializer

    @extend_schema(summary="Obtenir mon profil", tags=["Utilisateurs"])
    def get(self, request, *args, **kwargs):
        return Response(UserSerializer(request.user).data)

    @extend_schema(summary="Modifier mon profil", tags=["Utilisateurs"])
    def patch(self, request, *args, **kwargs):
        serializer = ProfilUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user).data)

    def get_object(self):
        return self.request.user


class UserListAPIView(generics.ListAPIView):
    """Liste des utilisateurs (admin uniquement)."""
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(summary="Lister les utilisateurs", tags=["Utilisateurs"])
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return User.objects.all().order_by('-date_joined')
        return User.objects.filter(id=user.id)
