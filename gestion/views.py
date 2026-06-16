from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db.models import Q

from users.models import User
from assurances.models import ProduitAssurance


def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_admin:
            return HttpResponseForbidden("Accès réservé aux administrateurs.")
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


# ── Utilisateurs ─────────────────────────────────────────────

@login_required
@admin_required
def utilisateurs_view(request):
    qs     = User.objects.all().order_by('-date_joined')
    role   = request.GET.get('role', '')
    search = request.GET.get('q', '')
    if role:
        qs = qs.filter(role=role)
    if search:
        qs = qs.filter(
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)  |
            Q(username__icontains=search)   |
            Q(email__icontains=search)
        )
    stats = {
        'total':   User.objects.count(),
        'clients': User.objects.filter(role='CLIENT').count(),
        'agents':  User.objects.filter(role='AGENT').count(),
        'admins':  User.objects.filter(role='ADMIN').count(),
        'actifs':  User.objects.filter(is_active=True).count(),
    }
    return render(request, 'gestion/utilisateurs.html', {
        'users':       qs,
        'stats':       stats,
        'role_filtre': role,
        'search':      search,
    })


@login_required
@admin_required
def utilisateur_form_view(request, user_id=None):
    instance = get_object_or_404(User, id=user_id) if user_id else None

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name  = request.POST.get('last_name',  '').strip()
        email      = request.POST.get('email',      '').strip()
        telephone  = request.POST.get('telephone',  '').strip()
        region     = request.POST.get('region',     '').strip()
        role       = request.POST.get('role', 'CLIENT')
        is_active  = request.POST.get('is_active') == '1'

        if instance:
            instance.first_name = first_name
            instance.last_name  = last_name
            instance.email      = email
            instance.telephone  = telephone
            instance.region     = region
            instance.role       = role
            instance.is_active  = is_active
            instance.save()
            messages.success(request, f'Utilisateur {instance.get_full_name()} mis à jour.')
        else:
            username = request.POST.get('username', '').strip()
            password = request.POST.get('password', '')
            if not username or not password:
                messages.error(request, 'Le nom d\'utilisateur et le mot de passe sont requis.')
                return render(request, 'gestion/utilisateur_form.html', {'instance': None})
            if User.objects.filter(username=username).exists():
                messages.error(request, f'Le nom d\'utilisateur « {username} » existe déjà.')
                return render(request, 'gestion/utilisateur_form.html', {'instance': None})
            user = User.objects.create_user(
                username=username, password=password,
                first_name=first_name, last_name=last_name,
                email=email, telephone=telephone,
                region=region, role=role, is_active=is_active,
            )
            messages.success(request, f'Utilisateur {user.get_full_name()} créé avec succès.')
        return redirect('gestion:utilisateurs')

    return render(request, 'gestion/utilisateur_form.html', {'instance': instance})


@login_required
@admin_required
def toggle_user_actif(request, user_id):
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)
        if user == request.user:
            messages.error(request, 'Vous ne pouvez pas désactiver votre propre compte.')
        else:
            user.is_active = not user.is_active
            user.save()
            etat = 'activé' if user.is_active else 'désactivé'
            messages.success(request, f'Compte de {user.get_full_name()} {etat}.')
    return redirect('gestion:utilisateurs')


# ── Produits assurance ────────────────────────────────────────

@login_required
@admin_required
def produits_view(request):
    produits = ProduitAssurance.objects.all().order_by('-id')
    return render(request, 'gestion/produits_assurance.html', {'produits': produits})


@login_required
@admin_required
def produit_form_view(request, produit_id=None):
    instance = get_object_or_404(ProduitAssurance, id=produit_id) if produit_id else None

    if request.method == 'POST':
        nom             = request.POST.get('nom',             '').strip()
        type_assurance  = request.POST.get('type_assurance',  '')
        description     = request.POST.get('description',     '').strip()
        prime_mensuelle = request.POST.get('prime_mensuelle', 0)
        capital_garanti = request.POST.get('capital_garanti', 0)
        actif           = request.POST.get('actif') == '1'

        if not nom or not type_assurance:
            messages.error(request, 'Le nom et le type sont obligatoires.')
            return render(request, 'gestion/produit_form.html', {'instance': instance})

        if instance:
            instance.nom             = nom
            instance.type_assurance  = type_assurance
            instance.description     = description
            instance.prime_mensuelle = prime_mensuelle
            instance.capital_garanti = capital_garanti
            instance.actif           = actif
            instance.save()
            messages.success(request, f'Produit « {instance.nom} » mis à jour.')
        else:
            ProduitAssurance.objects.create(
                nom=nom, type_assurance=type_assurance,
                description=description, prime_mensuelle=prime_mensuelle,
                capital_garanti=capital_garanti, actif=actif,
            )
            messages.success(request, f'Produit « {nom} » créé avec succès.')
        return redirect('gestion:produits')

    return render(request, 'gestion/produit_form.html', {'instance': instance})


@login_required
@admin_required
def toggle_produit_actif(request, produit_id):
    if request.method == 'POST':
        produit = get_object_or_404(ProduitAssurance, id=produit_id)
        produit.actif = not produit.actif
        produit.save()
        etat = 'activé' if produit.actif else 'désactivé'
        messages.success(request, f'Produit « {produit.nom} » {etat}.')
    return redirect('gestion:produits')
