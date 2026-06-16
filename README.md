# COFINANCE CI — Plateforme de microfinance et assurance mobile

Plateforme numérique intégrée de gestion de microcédits, d'assurance mobile et de support client en temps réel, développée pour COFINANCE CI.

---

## Prérequis

- Python 3.11 ou supérieur
- pip
- Git

---

## Installation

### 1. Cloner le dépôt

```bash
git clone <url-du-depot>
cd "CofinanceCI"
```

### 2. Créer et activer l'environnement virtuel

**Windows :**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS :**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Appliquer les migrations

```bash
python manage.py migrate
```

### 5. Créer le premier compte administrateur

```bash
python manage.py shell
```

```python
from users.models import User
User.objects.create_superuser(
    username='admin',
    password='votre_mot_de_passe',
    first_name='Prénom',
    last_name='Nom',
    email='admin@cofci.ci',
    role='ADMIN',
)
exit()
```

### 6. Collecter les fichiers statiques (production uniquement)

```bash
python manage.py collectstatic
```

### 7. Lancer le serveur de développement

```bash
python manage.py runserver
```

L'application est accessible sur **http://127.0.0.1:8000**

---

## Modules fonctionnels

| Module                 | URL                       | Description                  |
|------------------------|---------------------------|------------------------------|
| Tableau de bord        | `/`                       | Vue d'ensemble selon le rôle |
| Crédits (client)       | `/credits/`               | Demandes et suivi des crédits|
| Crédits (agent)        | `/credits/gestion/`       | Traitement des dossiers      |
| Remboursements (client)| `/remboursements/`        | Paiement des échéances       |
| Remboursements (agent) | `/remboursements/gestion/`| Suivi par client             |
| Assurances             | `/assurances/`            | Souscription et gestion      |
| Chat support           | `/chat/`                  | Messagerie temps réel        |
| Notifications          | `/notifications/`         | Centre de notifications      |
| Espace admin           | `/gestion/`               | CRUD utilisateurs et produits|
| API REST               | `/api/`                   | Endpoints JSON               |
| Documentation API      | `/api/docs/`              | Interface Swagger            |

---

## Rôles utilisateurs

| Rôle     | Accès                                                       |
|----------|-------------------------------------------------------------|
| `CLIENT` | Espace personnel, crédits, remboursements, assurances, chat |
| `AGENT`  | Gestion des dossiers crédits, remboursements, support chat  |
| `ADMIN`  | Accès complet + gestion des utilisateurs et produits        |

---

## Jeu de données de démonstration

Une commande peuple la base avec des utilisateurs, crédits, remboursements, assurances et messages de chat prêts à l'emploi.

```bash
# Premier lancement
python manage.py seed_db

# Remettre à zéro et recréer toutes les données
python manage.py seed_db --reset
```

### Comptes créés

| Username  | Mot de passe | Rôle   |
|-----------|--------------|--------|
| `admin`   | Admin1234!   | ADMIN  |
| `agent01` | Agent1234!   | AGENT  |
| `agent02` | Agent1234!   | AGENT  |
| `client01`| Client1234!  | CLIENT |
| `client02`| Client1234!  | CLIENT |
| `client03`| Client1234!  | CLIENT |
| `client04`| Client1234!  | CLIENT |
| `client05`| Client1234!  | CLIENT |

### Données générées

| Catégorie       | Quantité | Détail                                              |
|-----------------|----------|-----------------------------------------------------|
| Utilisateurs    | 8        | 1 admin, 2 agents, 5 clients                        |
| Crédits         | 8        | Tous les statuts couverts (soumis, approuvé, décaissé, rejeté…) |
| Échéances       | Variable | Avec statuts PAYEE / EN_ATTENTE / EN_RETARD         |
| Paiements       | Variable | Via Orange Money, Wave, MTN MoMo, Espèces           |
| Assurances      | 3        | Produits Vie et Décès-Invalidité                    |
| Souscriptions   | 7        | Dont une expirant dans moins de 15 jours            |
| Conversations   | 5        | 25 messages réalistes entre clients et agents       |
| Notifications   | 13       | Pour tous les rôles                                 |

---

## Notifications automatiques d'expiration d'assurance

Une commande de gestion doit être planifiée quotidiennement pour envoyer les alertes d'expiration et mettre à jour les statuts :

```bash
python manage.py verifier_assurances
```

**Planification sous Linux (crontab) :**
```bash
crontab -e
# Ajouter la ligne suivante (exécution chaque jour à 7h) :
0 7 * * * /chemin/vers/venv/bin/python /chemin/vers/projet/manage.py verifier_assurances
```

**Planification sous Windows (Planificateur de tâches) :**
- Programme : `C:\...\venv\Scripts\python.exe`
- Arguments : `manage.py verifier_assurances`
- Déclencheur : quotidien

---

## Configuration base de données

### Développement — SQLite (par défaut)

Aucune configuration supplémentaire requise. La base `db.sqlite3` est créée automatiquement.

### Production — PostgreSQL

Dans `cofci/settings.py`, remplacer la configuration `DATABASES` par :

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'cofci_db',
        'USER': 'cofci_user',
        'PASSWORD': 'votre_mot_de_passe',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

Puis appliquer les migrations :
```bash
python manage.py migrate
```

---

## Configuration email

Les emails transactionnels (bienvenue, alerte connexion, changement de mot de passe) sont configurés dans `cofci/settings.py` :

```python
EMAIL_HOST      = 'smtp.gmail.com'
EMAIL_PORT      = 465
EMAIL_USE_SSL   = True
EMAIL_HOST_USER = 'votre_email@gmail.com'
EMAIL_HOST_PASSWORD = 'votre_mot_de_passe_application'
```

---

## Chat en temps réel (WebSocket)

Le chat utilise **Django Channels** avec **Daphne** comme serveur ASGI. En développement, `daphne` est inclus dans `INSTALLED_APPS` et prend automatiquement la main sur `runserver`.

En production, lancer Daphne directement :
```bash
daphne -b 0.0.0.0 -p 8000 cofci.asgi:application
```

---

## API REST

L'API est documentée automatiquement via **drf-spectacular**.

- **Swagger UI** : http://127.0.0.1:8000/api/docs/
- **Redoc** : http://127.0.0.1:8000/api/docs/redoc/
- **Schéma OpenAPI** : http://127.0.0.1:8000/api/schema/

### Authentification JWT

```bash
# Obtenir un token
POST /api/auth/login/
{ "username": "...", "password": "..." }

# Utiliser le token
Authorization: Bearer <access_token>

# Rafraîchir le token
POST /api/auth/refresh/
{ "refresh": "<refresh_token>" }
```

---

## Structure du projet

```
BENDE Django/
├── cofci/              # Configuration principale (settings, urls, asgi)
├── users/              # Authentification et gestion des comptes
├── credits/            # Demandes de microcrédit
├── remboursements/     # Échéanciers et paiements
├── assurances/         # Produits et souscriptions
├── notifications/      # Système de notifications
├── chat/               # Support client en temps réel
├── gestion/            # Espace administrateur
├── templates/          # Templates HTML
├── static/             # CSS, JS, images
├── media/              # Fichiers uploadés
├── requirements.txt    # Dépendances Python
└── manage.py
```

---

## Stack technique

| Composant                     | Version   |
|-------------------------------|-----------|
| Python                        | 3.11+     |
| Django                        | 6.0.6     |
| Django REST Framework         | 3.17.1    |
| Django Channels               | 4.3.2     |
| Daphne (ASGI)                 | 4.2.2     |
| drf-spectacular               | 0.29.0    |
| djangorestframework-simplejwt | 5.5.1     |
| Base de données dev           | SQLite    |
| Base de données prod          | PostgreSQL|
