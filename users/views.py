from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from .models import User
from .forms import RegisterForm
from .emails import envoyer_bienvenue, envoyer_alerte_connexion, envoyer_confirmation_mdp


@ensure_csrf_cookie
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Alerte email de connexion
            ip         = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR', 'inconnue'))
            if ',' in ip:
                ip = ip.split(',')[0].strip()
            user_agent = request.META.get('HTTP_USER_AGENT', 'inconnu')
            envoyer_alerte_connexion(user, ip, user_agent, timezone.now())
            return redirect('dashboard')
        else:
            messages.error(request, 'Identifiants incorrects.')

    return render(request, 'users/login.html', {})


@ensure_csrf_cookie
def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            # Email de bienvenue
            envoyer_bienvenue(user)
            messages.success(request, f'Bienvenue {user.first_name} ! Votre compte a été créé.')
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
            return render(request, 'users/register.html', {'form': form})

    return render(request, 'users/register.html', {'form': RegisterForm()})


def logout_view(request):
    logout(request)
    return redirect('users:login')


@login_required
def profil_view(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name  = request.POST.get('last_name',  user.last_name)
        user.email      = request.POST.get('email',      user.email)
        user.telephone  = request.POST.get('telephone',  user.telephone)
        user.region     = request.POST.get('region',     user.region)
        user.save()
        messages.success(request, 'Profil mis à jour avec succès.')
        return redirect('users:profil')

    return render(request, 'users/profil.html')


@login_required
def changer_mdp_view(request):
    form = PasswordChangeForm(request.user)

    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Maintenir la session active après changement de mot de passe
            update_session_auth_hash(request, user)
            # Email de confirmation
            envoyer_confirmation_mdp(user)
            messages.success(request, 'Mot de passe modifié avec succès. Un email de confirmation vous a été envoyé.')
            return redirect('users:profil')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)

    return render(request, 'users/changer_mdp.html', {'form': form})


@login_required
def dashboard_view(request):
    return redirect('dashboard')
