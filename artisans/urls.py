# artisans/urls.py
from django.urls import path
from . import views

app_name = "artisans"

urlpatterns = [
    path("", views.home_view, name="home"),
    path("tableau-de-bord/", views.artisan_dashboard_view, name="dashboard"),
    path("tableau-de-bord/disponibilite/", views.toggle_disponible_view, name="toggle_disponible"),
    path("api/delegations/", views.delegations_api_view, name="api_delegations"),
    path("artisan/<int:pk>/", views.artisan_detail_view, name="detail"),
    path("devenir-artisan/", views.register_artisan_view, name="register_artisan"),
    path("mes-realisations/", views.mes_realisations_view, name="mes_realisations"),
    path("ajouter-realisation/", views.add_realisation_view, name="add_realisation"),
    path("realisation/<int:pk>/supprimer/", views.delete_realisation_view, name="delete_realisation"),

    # Panneau d'administration personnalisé
    path("admin-panel/", views.admin_hub_view, name="admin_hub"),
    path("admin-panel/utilisateur/<int:pk>/modifier/", views.admin_user_edit_view, name="admin_user_edit"),
    path("admin-panel/utilisateur/<int:pk>/supprimer/", views.admin_user_delete_view, name="admin_user_delete"),
    path("admin-panel/artisan/<int:pk>/modifier/", views.admin_artisan_edit_view, name="admin_artisan_edit"),
    path("admin-panel/artisan/<int:pk>/verifier/", views.admin_artisan_toggle_verify_view, name="admin_artisan_verify"),
    path("admin-panel/artisan/<int:pk>/supprimer/", views.admin_artisan_delete_view, name="admin_artisan_delete"),
    
    path("admin-panel/utilisateur/<int:pk>/mot-de-passe/", views.admin_user_password_view, name="admin_user_password"),
]