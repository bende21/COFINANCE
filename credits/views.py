from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import DemandeCrédit

TRANSITIONS_VALIDES = {
    'SOUMISE': 'EN_ANALYSE',
    'EN_ANALYSE': ['APPROUVEE', 'REJETEE'],
}


@login_required
def liste_view(request):
    credits = DemandeCrédit.objects.filter(client=request.user).order_by('-cree_le')
    return render(request, 'credits/liste.html', {'credits': credits})


@login_required
def detail_view(request, credit_id):
    if request.user.is_agent or request.user.is_admin:
        credit = get_object_or_404(DemandeCrédit, id=credit_id)
    else:
        credit = get_object_or_404(DemandeCrédit, id=credit_id, client=request.user)
    return render(request, 'credits/detail.html', {'credit': credit})


@login_required
def nouvelle_view(request):
    if request.method == 'POST':
        DemandeCrédit.objects.create(
            client=request.user,
            montant_demande=request.POST.get('montant_demande'),
            duree_mois=request.POST.get('duree_mois'),
            periodicite=request.POST.get('periodicite'),
            objet=request.POST.get('objet'),
            piece_justificative=request.FILES.get('piece_justificative'),
        )
        messages.success(request, 'Votre demande de crédit a été soumise avec succès.')
        return redirect('credits:liste')
    return render(request, 'credits/nouvelle.html')


@login_required
def gestion_view(request):
    if request.method == 'POST':
        credit_id = request.POST.get('credit_id')
        action = request.POST.get('action')
        credit = get_object_or_404(DemandeCrédit, id=credit_id)
        statuts_autorises = ['EN_ANALYSE', 'APPROUVEE', 'REJETEE', 'DECAISSEE']
        if action in statuts_autorises:
            credit.statut = action
            credit.agent = request.user
            if action == 'EN_ANALYSE':
                score = 50
                if credit.montant_demande <= 500_000:
                    score += 15
                if credit.duree_mois <= 12:
                    score += 15
                credit.score_eligibilite = score
            credit.save()
            messages.success(request, f'Dossier #{credit.id} mis à jour : {credit.get_statut_display()}.')
        return redirect('credits:gestion')
    credits = DemandeCrédit.objects.select_related('client').order_by('-cree_le')
    return render(request, 'credits/gestion.html', {'credits': credits})
