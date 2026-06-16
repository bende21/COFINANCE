from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('',                                        views.liste_view,       name='liste'),
    path('agent/',                                  views.agent_view,       name='agent'),
    path('<int:conversation_id>/',                  views.conversation_view, name='conversation'),
    path('<int:conversation_id>/assigner/',         views.assigner_view,    name='assigner'),
    path('<int:conversation_id>/fermer/',           views.fermer_view,      name='fermer'),
]
