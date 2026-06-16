from django.contrib import admin
from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'agent', 'sujet', 'statut', 'cree_le')
    list_filter = ('statut',)
    search_fields = ('client__username', 'agent__username', 'sujet')
    readonly_fields = ('cree_le', 'mis_a_jour_le')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'auteur', 'contenu', 'lu', 'horodatage')
    list_filter = ('lu',)
    search_fields = ('auteur__username', 'contenu')
