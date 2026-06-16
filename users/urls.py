from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('login/',                  views.login_view,      name='login'),
    path('register/',               views.register_view,   name='register'),
    path('logout/',                 views.logout_view,     name='logout'),
    path('profil/',                 views.profil_view,     name='profil'),
    path('changer-mot-de-passe/',   views.changer_mdp_view, name='changer_mdp'),
]
