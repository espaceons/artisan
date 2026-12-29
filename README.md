# Artisans TN

**Artisans TN** est une plateforme web Django permettant de mettre en relation les clients en Tunisie avec des artisans qualifiés (plombiers, électriciens, menuisiers, etc.), filtrables par métier, gouvernorat et délégation.

---
## Aperçu

### Page d'accueil & recherche
![Accueil Artisans TN](screenshots/accueil.png)

### Tableau de bord Artisan
![Tableau de bord Artisan](screenshots/dashboard.png)

### Panneau d'administration personnalisé
![Panneau d'administration](screenshots/admin_panel.png)


------
## Fonctionnalités principales

### Espace public (Clients & Visiteurs)
- Recherche et filtrage dynamique des artisans par **catégorie**, **gouvernorat** et **délégation**.
- Consultation des fiches détaillées (coordonnées, WhatsApp, disponibilité, galerie de réalisations, localisation).
- Publication d'avis clients avec note (1 à 5 étoiles) accessible aux visiteurs avec ou sans compte.

### Espace Artisan (`/tableau-de-bord/`)
- Tableau de bord dédié avec statistiques : note moyenne, nombre total d'avis, réalisations publiées et répartition des notes.
- Suivi du **taux de complétude** de la fiche et accès direct à la localisation sur **Google Maps**.
- Toggle rapide de disponibilité (*Disponible / Indisponible*).
- Gestion complète de la fiche professionnelle (`register_artisan`) et de la galerie de réalisations (`mes_realisations`).
- Filtrage des avis reçus par note et suppression sécurisée.
- Bouton de copie rapide du lien public de la fiche.

### Panneau d'administration personnalisé (`/admin-panel/`)
- Interface Bootstrap réservée aux comptes `is_staff` / `is_superuser`.
- Statistiques globales (utilisateurs, clients, artisans, artisans vérifiés).
- **CRUD complet** sur les utilisateurs (clients & artisans) et les fiches artisans.
- Validation du badge **Vérifié** en un clic.
- Réinitialisation sécurisée des mots de passe via `AdminPasswordChangeForm` (les mots de passe Django restent hachés et ne sont jamais affichés en clair).
- Accès également disponible à l'administration Django classique (`/admin/`).

---

## Structure du projet

```text
artisans/
├── accounts/          # Gestion des comptes, rôles (client/artisan), authentification
├── artisans/          # Fiches artisans, catégories, gouvernorats, délégations, dashboard & admin panel
├── reviews/           # Avis clients et notes
├── config/            # Configuration Django (settings, urls, wsgi/asgi)
├── templates/         # Templates HTML (Bootstrap 5.3 & Bootstrap Icons)
├── media/             # Fichiers uploadés en local (ignoré par Git)
├── manage.py
└── requirements.txt





Prérequis
Python 3.10 ou supérieur

Git

Installation en local (Windows / PowerShell)
Cloner le dépôt

PowerShell
git clone [https://github.com/espaceons/artisan.git](https://github.com/espaceons/artisan.git)
cd artisan
Créer et activer l'environnement virtuel

PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
Installer les dépendances

PowerShell
pip install -r requirements.txt
Appliquer les migrations

PowerShell
python manage.py migrate
Créer un compte administrateur

PowerShell
python manage.py createsuperuser
Vérifier le projet et lancer le serveur

PowerShell
python manage.py check
python manage.py runserver
Ouvrez ensuite : http://127.0.0.1:8000/

Sécurité et bonnes pratiques
Ne commitez jamais db.sqlite3, media/, venv/ ni .env (protégés via .gitignore).

Avant un déploiement en production, configurez DEBUG = False, ALLOWED_HOSTS et une SECRET_KEY via des variables d'environnement.

Auteur
espaceons — GitHub


---

### Ajouter et pousser ce `README.md` sur GitHub

Dans PowerShell (`D:\project_divers\artisans`) :

```powershell
git add README.md
git commit -m "Docs: ajout du README.md"
git push origin main