from django.urls import path
from . import views

app_name = 'assurances'

urlpatterns = [
    path('',                                        views.liste_view,    name='liste'),
    path('souscrire/<int:produit_id>/',             views.souscrire_view, name='souscrire'),
    path('resilier/<int:souscription_id>/',         views.resilier_view, name='resilier'),
]
