from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Conversation, Message


@login_required
def liste_view(request):
    if request.method == 'POST':
        conv = Conversation.objects.create(client=request.user)
        return redirect('chat:conversation', conversation_id=conv.id)

    conversations = Conversation.objects.filter(
        client=request.user
    ).order_by('-cree_le')
    return render(request, 'chat/liste.html', {'conversations': conversations})


@login_required
def agent_view(request):
    conversations = Conversation.objects.filter(
        statut__in=['OUVERTE', 'EN_COURS']
    ).select_related('client').order_by('-cree_le')
    return render(request, 'chat/agent.html', {'conversations': conversations})


@login_required
def conversation_view(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id)
    if request.user.is_agent or request.user.is_admin:
        conversations = Conversation.objects.filter(
            statut__in=['OUVERTE', 'EN_COURS']
        ).select_related('client').order_by('-cree_le')
    else:
        conversations = Conversation.objects.filter(client=request.user).order_by('-cree_le')
    messages_list = Message.objects.filter(
        conversation=conversation
    ).select_related('auteur').order_by('horodatage')
    return render(request, 'chat/conversation.html', {
        'conversation':    conversation,
        'conversation_id': conversation_id,
        'conversations':   conversations,
        'messages_list':   messages_list,
    })


@login_required
def assigner_view(request, conversation_id):
    """L'agent se rattache à la conversation."""
    if not (request.user.is_agent or request.user.is_admin):
        return redirect('dashboard')
    if request.method == 'POST':
        conversation = get_object_or_404(Conversation, id=conversation_id)
        if conversation.statut == 'FERMEE':
            messages.error(request, 'Cette conversation est déjà fermée.')
        elif conversation.agent is None:
            conversation.agent = request.user
            conversation.statut = 'EN_COURS'
            conversation.save()
            from notifications.models import Notification
            Notification.objects.create(
                destinataire=conversation.client,
                type='SUPPORT',
                titre='Un agent a rejoint votre conversation',
                message=f'{request.user.get_full_name()} a pris en charge votre demande de support (conversation #{conversation.id}).',
            )
            messages.success(request, 'Vous avez pris en charge cette conversation.')
    return redirect('chat:conversation', conversation_id=conversation_id)


@login_required
def fermer_view(request, conversation_id):
    """Ferme la conversation (agent/admin)."""
    if not (request.user.is_agent or request.user.is_admin):
        return redirect('dashboard')
    if request.method == 'POST':
        conversation = get_object_or_404(Conversation, id=conversation_id)
        if conversation.statut != 'FERMEE':
            conversation.statut = 'FERMEE'
            conversation.save()
            from notifications.models import Notification
            Notification.objects.create(
                destinataire=conversation.client,
                type='SUPPORT',
                titre='Conversation clôturée',
                message=f'Votre demande de support (conversation #{conversation.id}) a été clôturée. N\'hésitez pas à en ouvrir une nouvelle si besoin.',
            )
            messages.success(request, f'Conversation #{conversation.id} clôturée.')
    return redirect('chat:agent')
