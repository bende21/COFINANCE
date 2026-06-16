from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenVerifyView

from users.api_views import RegisterAPIView, MeAPIView, UserListAPIView
from credits.api_views import (
    DemandeCréditListCreateAPIView, DemandeCréditDetailAPIView,
    StatutUpdateAPIView, ScoreAPIView,
)
from remboursements.api_views import (
    EcheanceListAPIView, EcheanceDetailAPIView,
    PaiementCreateAPIView, EcheancesEnRetardAPIView, ProchainesEcheancesAPIView,
)
from assurances.api_views import (
    ProduitAssuranceListAPIView, ProduitAssuranceDetailAPIView,
    SouscriptionListCreateAPIView, SouscriptionDetailAPIView,
    AssurancesExpirantAPIView, ResilierSouscriptionAPIView,
)
from notifications.api_views import (
    NotificationListAPIView, NotificationMarkReadAPIView,
    NotificationMarkAllReadAPIView, NotificationCountAPIView,
)
from chat.api_views import (
    ConversationListCreateAPIView, ConversationDetailAPIView,
    MessageCreateAPIView, AssignerAgentAPIView, FermerConversationAPIView,
)

urlpatterns = [
    # ── Documentation ──────────────────────────────────────────────
    path('schema/',        SpectacularAPIView.as_view(),        name='api-schema'),
    path('docs/',          SpectacularSwaggerView.as_view(url_name='api-schema'), name='api-docs'),
    path('docs/redoc/',    SpectacularRedocView.as_view(url_name='api-schema'),   name='api-redoc'),

    # ── Authentification JWT ────────────────────────────────────────
    path('auth/login/',         TokenObtainPairView.as_view(),  name='token_obtain_pair'),
    path('auth/refresh/',       TokenRefreshView.as_view(),     name='token_refresh'),
    path('auth/verify/',        TokenVerifyView.as_view(),      name='token_verify'),
    path('auth/register/',      RegisterAPIView.as_view(),      name='api-register'),

    # ── Utilisateurs ────────────────────────────────────────────────
    path('users/me/',           MeAPIView.as_view(),            name='api-me'),
    path('users/',              UserListAPIView.as_view(),       name='api-users'),

    # ── Crédits ─────────────────────────────────────────────────────
    path('credits/',                        DemandeCréditListCreateAPIView.as_view(), name='api-credits'),
    path('credits/<int:pk>/',               DemandeCréditDetailAPIView.as_view(),     name='api-credit-detail'),
    path('credits/<int:pk>/statut/',        StatutUpdateAPIView.as_view(),            name='api-credit-statut'),
    path('credits/<int:pk>/score/',         ScoreAPIView.as_view(),                   name='api-credit-score'),

    # ── Remboursements ──────────────────────────────────────────────
    path('echeances/',                      EcheanceListAPIView.as_view(),            name='api-echeances'),
    path('echeances/<int:pk>/',             EcheanceDetailAPIView.as_view(),          name='api-echeance-detail'),
    path('echeances/en-retard/',            EcheancesEnRetardAPIView.as_view(),       name='api-echeances-retard'),
    path('echeances/prochaines/',           ProchainesEcheancesAPIView.as_view(),     name='api-echeances-prochaines'),
    path('paiements/',                      PaiementCreateAPIView.as_view(),          name='api-paiements'),

    # ── Assurances ──────────────────────────────────────────────────
    path('produits-assurance/',             ProduitAssuranceListAPIView.as_view(),    name='api-produits'),
    path('produits-assurance/<int:pk>/',    ProduitAssuranceDetailAPIView.as_view(),  name='api-produit-detail'),
    path('souscriptions/',                  SouscriptionListCreateAPIView.as_view(),  name='api-souscriptions'),
    path('souscriptions/<int:pk>/',         SouscriptionDetailAPIView.as_view(),      name='api-souscription-detail'),
    path('souscriptions/<int:pk>/resilier/',ResilierSouscriptionAPIView.as_view(),    name='api-resilier'),
    path('assurances/expirant/',            AssurancesExpirantAPIView.as_view(),      name='api-assurances-expirant'),

    # ── Notifications ───────────────────────────────────────────────
    path('notifications/',                  NotificationListAPIView.as_view(),        name='api-notifications'),
    path('notifications/count/',            NotificationCountAPIView.as_view(),       name='api-notif-count'),
    path('notifications/mark-all-read/',    NotificationMarkAllReadAPIView.as_view(), name='api-notif-all-read'),
    path('notifications/<int:pk>/read/',    NotificationMarkReadAPIView.as_view(),    name='api-notif-read'),

    # ── Chat ────────────────────────────────────────────────────────
    path('conversations/',                  ConversationListCreateAPIView.as_view(),  name='api-conversations'),
    path('conversations/<int:pk>/',         ConversationDetailAPIView.as_view(),      name='api-conversation-detail'),
    path('conversations/<int:pk>/assigner/',AssignerAgentAPIView.as_view(),           name='api-assigner-agent'),
    path('conversations/<int:pk>/fermer/',  FermerConversationAPIView.as_view(),      name='api-fermer'),
    path('messages/',                       MessageCreateAPIView.as_view(),           name='api-messages'),
]
