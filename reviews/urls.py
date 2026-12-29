# reviews/urls.py
from django.urls import path
from . import views

app_name = "reviews"

urlpatterns = [
    path("ajouter/<int:artisan_id>/", views.add_review_view, name="add_review"),
    path("avis/<int:review_id>/supprimer/", views.delete_review_view, name="delete_review"),
]