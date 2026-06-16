"""
Commande de démonstration : python manage.py seed_db
Peuple la base avec des utilisateurs, crédits, remboursements,
assurances et messages de chat réalistes pour COFINANCE CI.
"""

from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from users.models import User
from credits.models import DemandeCrédit
from remboursements.models import Echeance, Paiement
from assurances.models import ProduitAssurance, Souscription
from chat.models import Conversation, Message
from notifications.models import Notification


# ---------------------------------------------------------------------------
# Données brutes
# ---------------------------------------------------------------------------

USERS = [
    # (username, password, first_name, last_name, role, telephone, region, dob)
    ("admin",    "Admin1234!", "Konan",   "Adjoua",   "ADMIN",  "+22507000001", "Abidjan",     date(1985, 3, 12)),
    ("agent01",  "Agent1234!", "Bamba",   "Seydou",   "AGENT",  "+22507000002", "Bouaké",      date(1990, 7, 25)),
    ("agent02",  "Agent1234!", "Coulibaly","Mariam",  "AGENT",  "+22507000003", "San-Pédro",   date(1988, 11, 3)),
    ("client01", "Client1234!","Yao",     "Koffi",    "CLIENT", "+22507000011", "Abidjan",     date(1995, 1, 18)),
    ("client02", "Client1234!","Koné",    "Aminata",  "CLIENT", "+22507000012", "Yamoussoukro",date(1993, 6, 30)),
    ("client03", "Client1234!","Touré",   "Ibrahim",  "CLIENT", "+22507000013", "Bouaké",      date(1987, 4, 14)),
    ("client04", "Client1234!","Diallo",  "Fatoumata","CLIENT", "+22507000014", "Daloa",       date(1998, 9, 22)),
    ("client05", "Client1234!","N'Guessan","Serge",   "CLIENT", "+22507000015", "Korhogo",     date(1991, 12, 5)),
]

PRODUITS_ASSURANCE = [
    # (nom, type, description, prime_mensuelle, capital_garanti)
    (
        "Sécurité Famille",
        "VIE",
        "Assurance vie couvrant le décès toutes causes. Protège votre famille en cas de disparition prématurée.",
        5_000,
        2_000_000,
    ),
    (
        "Protection Crédit",
        "DECES_INVALIDITE",
        "Solde le capital restant dû en cas de décès ou d'invalidité permanente du souscripteur.",
        3_500,
        1_500_000,
    ),
    (
        "Plan Avenir",
        "VIE",
        "Épargne-vie avec garantie décès. Constitue un capital pour vos projets à long terme.",
        8_000,
        5_000_000,
    ),
]


class Command(BaseCommand):
    help = "Peuple la base de données avec des données de démonstration pour COFINANCE CI."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Supprime toutes les données existantes avant de recréer.",
        )

    def handle(self, *args, **options):
        if options["reset"]:
            self.stdout.write(self.style.WARNING("Suppression des données existantes…"))
            self._reset()

        with transaction.atomic():
            users      = self._create_users()
            produits   = self._create_produits()
            credits    = self._create_credits(users)
            self._create_echeances(credits, users)
            self._create_souscriptions(users, produits)
            self._create_chat(users)
            self._create_notifications(users, credits)

        self.stdout.write(self.style.SUCCESS("\nBase de données peuplée avec succès !"))
        self.stdout.write("")
        self.stdout.write("  Comptes disponibles :")
        self.stdout.write("  +--------------+-----------------+---------+")
        self.stdout.write("  | username     | mot de passe    | role    |")
        self.stdout.write("  +--------------+-----------------+---------+")
        for u in USERS:
            self.stdout.write(f"  | {u[0]:<12} | {u[1]:<15} | {u[4]:<7} |")
        self.stdout.write("  +--------------+-----------------+---------+")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _reset(self):
        Notification.objects.all().delete()
        Message.objects.all().delete()
        Conversation.objects.all().delete()
        Souscription.objects.all().delete()
        ProduitAssurance.objects.all().delete()
        Paiement.objects.all().delete()
        Echeance.objects.all().delete()
        DemandeCrédit.objects.all().delete()
        User.objects.filter(username__in=[u[0] for u in USERS]).delete()

    def _create_users(self):
        created = {}
        for username, password, first, last, role, tel, region, dob in USERS:
            user, new = User.objects.get_or_create(
                username=username,
                defaults=dict(
                    first_name=first,
                    last_name=last,
                    email=f"{username}@cofci.ci",
                    role=role,
                    telephone=tel,
                    region=region,
                    date_naissance=dob,
                    is_staff=(role == "ADMIN"),
                    is_superuser=(role == "ADMIN"),
                ),
            )
            if new:
                user.set_password(password)
                user.save()
                self.stdout.write(f"  [+] Utilisateur créé : {username}")
            else:
                self.stdout.write(f"  [~] Utilisateur existant : {username}")
            created[username] = user
        return created

    def _create_produits(self):
        produits = []
        for nom, type_a, desc, prime, capital in PRODUITS_ASSURANCE:
            p, new = ProduitAssurance.objects.get_or_create(
                nom=nom,
                defaults=dict(
                    type_assurance=type_a,
                    description=desc,
                    prime_mensuelle=Decimal(str(prime)),
                    capital_garanti=Decimal(str(capital)),
                    actif=True,
                ),
            )
            if new:
                self.stdout.write(f"  [+] Produit assurance : {nom}")
            produits.append(p)
        return produits

    def _create_credits(self, users):
        agent1  = users["agent01"]
        agent2  = users["agent02"]
        credits_data = [
            # (client, agent, montant, duree, periodicite, objet, statut, taux, score)
            (users["client01"], agent1, 500_000,   12, "MENSUEL",      "Achat de matériel agricole pour la saison des pluies", "DECAISSEE", Decimal("2.5"),  85),
            (users["client01"], agent1, 250_000,    6, "MENSUEL",      "Fonds de roulement pour commerce de détail",           "APPROUVEE", Decimal("2.5"),  78),
            (users["client02"], agent1, 750_000,   18, "MENSUEL",      "Extension de boutique et renouvellement de stock",     "DECAISSEE", Decimal("3.0"),  90),
            (users["client02"], agent2, 200_000,    3, "HEBDOMADAIRE", "Achat de marchandises pour revente rapide",            "SOUMISE",   Decimal("2.5"),  None),
            (users["client03"], agent2, 1_000_000, 24, "MENSUEL",      "Financement de formation professionnelle et équipement","EN_ANALYSE",Decimal("3.0"), 65),
            (users["client03"], agent1, 150_000,    3, "HEBDOMADAIRE", "Besoin en trésorerie urgente",                         "REJETEE",   Decimal("2.5"),  42),
            (users["client04"], agent2, 400_000,   12, "MENSUEL",      "Achat d'un tricycle pour transport",                   "DECAISSEE", Decimal("2.5"),  80),
            (users["client05"], agent1, 300_000,    6, "MENSUEL",      "Démarrage d'activité d'élevage de poulets de chair",   "SOUMISE",   Decimal("2.5"),  None),
        ]

        credits = []
        for client, agent, montant, duree, perio, objet, statut, taux, score in credits_data:
            c = DemandeCrédit.objects.create(
                client=client,
                agent=agent,
                montant_demande=Decimal(str(montant)),
                duree_mois=duree,
                periodicite=perio,
                objet=objet,
                statut=statut,
                taux_interet=taux,
                score_eligibilite=Decimal(str(score)) if score else None,
                commentaire_agent="Dossier vérifié sur site." if statut not in ("SOUMISE",) else "",
            )
            credits.append(c)
            self.stdout.write(f"  [+] Crédit #{c.id} : {client.username} — {montant:,} FCFA ({statut})")
        return credits

    def _create_echeances(self, credits, users):
        agent1 = users["agent01"]
        agent2 = users["agent02"]

        for credit in credits:
            if credit.statut not in ("DECAISSEE", "APPROUVEE"):
                continue

            if credit.periodicite == "HEBDOMADAIRE":
                nb_echeances = credit.duree_mois * 4
                delta = timedelta(weeks=1)
            else:
                nb_echeances = credit.duree_mois
                delta = timedelta(days=30)

            principal_par_echeance = credit.montant_demande / nb_echeances
            interet_par_echeance   = credit.montant_demande * credit.taux_interet / 100

            date_debut = date.today() - timedelta(days=credit.duree_mois * 15)

            for i in range(1, nb_echeances + 1):
                date_ech = date_debut + delta * i
                # Détermine le statut : passées → PAYEE, future proche → EN_ATTENTE
                if date_ech < date.today() - timedelta(days=30) and credit.statut == "DECAISSEE":
                    statut_ech = "PAYEE"
                elif date_ech < date.today() and credit.statut == "DECAISSEE":
                    statut_ech = "EN_RETARD" if i % 7 == 0 else "PAYEE"
                else:
                    statut_ech = "EN_ATTENTE"

                ech = Echeance.objects.create(
                    demande=credit,
                    numero=i,
                    date_echeance=date_ech,
                    montant_principal=principal_par_echeance.quantize(Decimal("0.01")),
                    montant_interet=interet_par_echeance.quantize(Decimal("0.01")),
                    statut=statut_ech,
                )

                if statut_ech == "PAYEE":
                    agent = agent1 if i % 2 == 0 else agent2
                    modes = ["ORANGE_MONEY", "WAVE", "MTN_MOMO", "ESPECES"]
                    Paiement.objects.create(
                        echeance=ech,
                        agent=agent,
                        montant_paye=ech.montant_total,
                        mode_paiement=modes[i % len(modes)],
                        reference_transaction=f"TXN{credit.id:03d}{i:04d}",
                    )

        self.stdout.write(f"  [+] Echéances et paiements générés")

    def _create_souscriptions(self, users, produits):
        today = date.today()
        souscriptions_data = [
            # (client, produit_idx, date_debut, statut)
            (users["client01"], 0, today - timedelta(days=200), "ACTIVE"),
            (users["client01"], 1, today - timedelta(days=400), "EXPIREE"),
            (users["client02"], 2, today - timedelta(days=10),  "ACTIVE"),
            (users["client02"], 0, today - timedelta(days=355), "ACTIVE"),   # expire dans 10 jours
            (users["client03"], 1, today - timedelta(days=100), "ACTIVE"),
            (users["client04"], 0, today - timedelta(days=50),  "ACTIVE"),
            (users["client05"], 2, today - timedelta(days=500), "EXPIREE"),
        ]

        for client, prod_idx, debut, statut in souscriptions_data:
            produit = produits[prod_idx]
            fin = debut + timedelta(days=365)
            s = Souscription.objects.create(
                client=client,
                produit=produit,
                statut=statut,
                date_debut=debut,
                date_fin=fin,
                notification_envoyee=(statut == "EXPIREE"),
            )
            self.stdout.write(f"  [+] Souscription #{s.id} : {client.username} — {produit.nom} ({statut})")

    def _create_chat(self, users):
        agent1  = users["agent01"]
        agent2  = users["agent02"]

        convs = [
            # (client, agent, sujet, statut, messages: [(auteur_key, contenu), ...])
            (
                users["client01"], agent1,
                "Question sur mon remboursement de novembre",
                "EN_COURS",
                [
                    ("client01", "Bonjour, j'aimerais savoir si mon paiement de novembre a bien été enregistré."),
                    ("agent01",  "Bonjour M. Yao, je vérifie votre dossier immédiatement."),
                    ("agent01",  "Oui, votre échéance du mois de novembre est bien marquée comme payée. Référence TXN001001."),
                    ("client01", "Merci beaucoup pour la réponse rapide !"),
                    ("agent01",  "Avec plaisir. N'hésitez pas si vous avez d'autres questions."),
                ],
            ),
            (
                users["client02"], agent1,
                "Souscription assurance Plan Avenir",
                "OUVERTE",
                [
                    ("client02", "Bonjour, je souhaite avoir plus d'informations sur le Plan Avenir."),
                    ("agent01",  "Bonjour Mme Koné ! Le Plan Avenir est une épargne-vie avec une prime de 8 000 FCFA/mois et un capital garanti de 5 000 000 FCFA."),
                    ("client02", "C'est intéressant. Quels documents dois-je fournir pour souscrire ?"),
                    ("agent01",  "Il vous faut une pièce d'identité valide, un justificatif de domicile et votre numéro de téléphone Mobile Money."),
                ],
            ),
            (
                users["client03"], agent2,
                "Demande de rééchelonnement de crédit",
                "EN_COURS",
                [
                    ("client03", "Bonjour, j'ai des difficultés à honorer mes échéances ce mois-ci suite à un problème de santé."),
                    ("agent02",  "Bonjour M. Touré, je suis désolée d'apprendre cela. Pouvez-vous me donner plus de détails ?"),
                    ("client03", "J'ai été hospitalisé 2 semaines. Je pourrai reprendre les paiements le mois prochain."),
                    ("agent02",  "Merci pour l'information. Je vais soumettre une demande de report d'échéance auprès de notre équipe de gestion."),
                    ("agent02",  "Votre demande a été transmise. Vous recevrez une notification dès qu'elle sera traitée."),
                    ("client03", "Merci infiniment pour votre compréhension."),
                ],
            ),
            (
                users["client04"], agent2,
                "Problème de connexion à l'application",
                "FERMEE",
                [
                    ("client04", "Bonjour, je n'arrive pas à me connecter depuis ce matin."),
                    ("agent02",  "Bonjour Mme Diallo. Quel message d'erreur voyez-vous ?"),
                    ("client04", "Il me dit 'mot de passe incorrect' alors que je n'ai pas changé mon mot de passe."),
                    ("agent02",  "Je vais réinitialiser votre accès. Vous allez recevoir un email de réinitialisation."),
                    ("client04", "J'ai reçu l'email. Merci, ça marche maintenant !"),
                    ("agent02",  "Parfait ! Conversation clôturée. Bonne journée."),
                ],
            ),
            (
                users["client05"], agent1,
                "Information sur les délais de déblocage",
                "OUVERTE",
                [
                    ("client05", "Bonjour, ma demande de crédit a été approuvée hier. Dans combien de temps les fonds seront disponibles ?"),
                    ("agent01",  "Bonjour M. N'Guessan, félicitations ! Le déblocage intervient généralement sous 24 à 48h après signature du contrat."),
                    ("client05", "Le contrat a été signé ce matin."),
                    ("agent01",  "Dans ce cas, vous devriez recevoir les fonds sur votre compte Mobile Money avant demain soir."),
                ],
            ),
        ]

        base_time = timezone.now() - timedelta(days=5)

        for client, agent, sujet, statut, messages in convs:
            conv = Conversation.objects.create(
                client=client,
                agent=agent,
                sujet=sujet,
                statut=statut,
            )
            for idx, (auteur_key, contenu) in enumerate(messages):
                auteur = users[auteur_key]
                Message.objects.create(
                    conversation=conv,
                    auteur=auteur,
                    contenu=contenu,
                    lu=(auteur_key.startswith("agent")),
                )
            self.stdout.write(f"  [+] Conversation #{conv.id} : {client.username} <-> {agent.username} ({len(messages)} messages)")

    def _create_notifications(self, users, credits):
        notifs = [
            (users["client01"], "CREDIT",        "Crédit approuvé",               "Votre demande de crédit de 500 000 FCFA a été approuvée. Les fonds seront débloqués sous 48h."),
            (users["client01"], "REMBOURSEMENT", "Échéance bientôt due",           "Votre prochaine échéance de remboursement est prévue dans 5 jours."),
            (users["client02"], "ASSURANCE",     "Assurance expirant bientôt",     "Votre assurance Sécurité Famille expire dans 10 jours. Pensez à la renouveler."),
            (users["client02"], "CREDIT",        "Crédit décaissé",                "Le montant de 750 000 FCFA a été versé sur votre compte Orange Money."),
            (users["client03"], "CREDIT",        "Dossier en analyse",             "Votre demande de crédit est actuellement en cours d'analyse par notre équipe."),
            (users["client03"], "CHAT",          "Nouveau message de votre agent", "Votre agent vous a répondu concernant votre demande de rééchelonnement."),
            (users["client04"], "CREDIT",        "Crédit décaissé",                "Le montant de 400 000 FCFA a été versé sur votre compte Wave."),
            (users["client04"], "SYSTEME",       "Connexion depuis un nouvel appareil", "Une connexion à votre compte a été détectée depuis un nouvel appareil."),
            (users["client05"], "CREDIT",        "Demande reçue",                  "Votre demande de crédit de 300 000 FCFA a bien été reçue et sera traitée prochainement."),
            (users["agent01"],  "SUPPORT",       "Nouvelle conversation ouverte",  "Un client a ouvert une nouvelle conversation : 'Information sur les délais de déblocage'."),
            (users["agent01"],  "CREDIT",        "Dossier à traiter",              "Un nouveau dossier de crédit de 300 000 FCFA attend votre traitement."),
            (users["agent02"],  "SUPPORT",       "Message client en attente",      "M. Touré attend votre réponse depuis plus de 2 heures."),
            (users["admin"],    "SYSTEME",       "Rapport mensuel disponible",     "Le rapport d'activité du mois est disponible dans l'espace administrateur."),
        ]

        for destinataire, type_n, titre, message in notifs:
            Notification.objects.create(
                destinataire=destinataire,
                type=type_n,
                titre=titre,
                message=message,
                lu=False,
            )

        self.stdout.write(f"  [+] {len(notifs)} notifications créées")
