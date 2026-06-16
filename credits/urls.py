from django.urls import path
from . import views

app_name = 'credits'

urlpatterns = [
    path('',                    views.liste_view,   name='liste'),
    path('nouvelle/',           views.nouvelle_view, name='nouvelle'),
    path('gestion/',            views.gestion_view,  name='gestion'),
    path('<int:credit_id>/',    views.detail_view,   name='detail'),
]
