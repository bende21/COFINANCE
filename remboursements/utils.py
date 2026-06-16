import calendar
from decimal import Decimal, ROUND_HALF_UP
from datetime import date, timedelta
from .models import Echeance


def _add_months(d, months):
    """Ajouter N mois à une date sans dateutil."""
    month = d.month + months - 1
    year  = d.year + month // 12
    month = month % 12 + 1
    day   = min(d.day, calendar.monthrange(year, month)[1])
    return d.replace(year=year, month=month, day=day)


def generer_echeancier(demande):
    """
    Génère l'échéancier de remboursement pour une demande décaissée.
    Utilise la méthode des annuités constantes (amortissement français).
    """
    # Supprimer un éventuel échéancier précédent
    Echeance.objects.filter(demande=demande).delete()

    montant      = Decimal(str(demande.montant_demande))
    taux_mensuel = Decimal(str(demande.taux_interet)) / Decimal('100')
    duree        = demande.duree_mois
    today        = date.today()

    if demande.periodicite == 'HEBDOMADAIRE':
        nb_echeances = duree * 4
        taux_periode = taux_mensuel / Decimal('4')
        date_fn = lambda i: today + timedelta(weeks=i)
    else:  # MENSUEL
        nb_echeances = duree
        taux_periode = taux_mensuel
        date_fn = lambda i: _add_months(today, i)

    # Annuité constante : M = C * r / (1 - (1+r)^-n)
    r = taux_periode
    n = nb_echeances
    if r > 0:
        annuite = montant * r / (1 - (1 + r) ** (-n))
    else:
        annuite = montant / n

    solde    = montant
    objets   = []

    for i in range(1, nb_echeances + 1):
        interet   = (solde * r).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
        principal = (annuite - interet).quantize(Decimal('1'), rounding=ROUND_HALF_UP)

        # Dernière échéance : solde restant pour éviter les erreurs d'arrondi
        if i == nb_echeances:
            principal = solde

        objets.append(Echeance(
            demande          = demande,
            numero           = i,
            date_echeance    = date_fn(i),
            montant_principal= principal,
            montant_interet  = interet,
            penalite         = Decimal('0'),
            statut           = 'EN_ATTENTE',
        ))
        solde = (solde - principal).quantize(Decimal('1'), rounding=ROUND_HALF_UP)

    Echeance.objects.bulk_create(objets)
    return len(objets)
