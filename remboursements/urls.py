from django.urls import path
from . import views

app_name = 'remboursements'

urlpatterns = [
    path('',                                        views.liste_view,                name='liste'),
    path('gestion/',                                views.gestion_view,              name='gestion'),
    path('gestion/client/<int:client_id>/',         views.client_remboursements_view, name='client_detail'),
    path('payer/<int:echeance_id>/',                views.payer_view,                name='payer'),
]
