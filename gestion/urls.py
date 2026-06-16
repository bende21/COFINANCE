from django.urls import path
from . import views

app_name = 'gestion'

urlpatterns = [
    # Utilisateurs
    path('utilisateurs/',                    views.utilisateurs_view,     name='utilisateurs'),
    path('utilisateurs/creer/',              views.utilisateur_form_view, name='utilisateur_creer'),
    path('utilisateurs/<int:user_id>/',      views.utilisateur_form_view, name='utilisateur_modifier'),
    path('utilisateurs/<int:user_id>/toggle/', views.toggle_user_actif,   name='toggle_user'),
    # Produits assurance
    path('produits/',                           views.produits_view,       name='produits'),
    path('produits/creer/',                     views.produit_form_view,   name='produit_creer'),
    path('produits/<int:produit_id>/',          views.produit_form_view,   name='produit_modifier'),
    path('produits/<int:produit_id>/toggle/',   views.toggle_produit_actif, name='toggle_produit'),
]
