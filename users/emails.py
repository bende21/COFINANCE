from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone


def _send(sujet, template, context, destinataire):
    """Envoie un email HTML + texte brut."""
    if not destinataire:
        return
    context.setdefault('annee', timezone.now().year)
    html_body  = render_to_string(f'emails/{template}.html', context)
    text_body  = render_to_string(f'emails/{template}.txt',  context)
    msg = EmailMultiAlternatives(
        subject=sujet,
        body=text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[destinataire],
    )
    msg.attach_alternative(html_body, 'text/html')
    msg.send(fail_silently=True)


def envoyer_bienvenue(user):
    _send(
        sujet='Bienvenue sur COFINANCE CI 🎉',
        template='bienvenue',
        context={'user': user},
        destinataire=user.email,
    )


def envoyer_alerte_connexion(user, ip, user_agent, horodatage):
    _send(
        sujet='Nouvelle connexion à votre compte COFINANCE CI',
        template='connexion',
        context={
            'user':        user,
            'ip':          ip,
            'user_agent':  user_agent,
            'horodatage':  horodatage,
        },
        destinataire=user.email,
    )


def envoyer_confirmation_mdp(user):
    _send(
        sujet='Votre mot de passe a été modifié — COFINANCE CI',
        template='mdp_change',
        context={'user': user, 'horodatage': timezone.now()},
        destinataire=user.email,
    )
