from .models import Notification


def notifications_context(request):
    if not request.user.is_authenticated:
        return {}

    count = Notification.objects.filter(destinataire=request.user, lu=False).count()

    assurances_expirant = []
    if request.user.is_client:
        from assurances.models import Souscription
        subs = Souscription.objects.filter(client=request.user, statut='ACTIVE')
        assurances_expirant = [s for s in subs if s.expire_bientot]

    return {
        'notifications_non_lues': count,
        'assurances_expirant': assurances_expirant,
    }
