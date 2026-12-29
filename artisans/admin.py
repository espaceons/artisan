# artisans/admin.py
from django.contrib import admin
from .models import Artisan, Categorie, Delegation, Gouvernorat, Realisation


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("nom", "slug", "icone")
    prepopulated_fields = {"slug": ("nom",)}


@admin.register(Gouvernorat)
class GouvernoratAdmin(admin.ModelAdmin):
    list_display = ("nom",)


@admin.register(Delegation)
class DelegationAdmin(admin.ModelAdmin):
    list_display = ("nom", "gouvernorat")
    list_filter = ("gouvernorat",)


class RealisationInline(admin.TabularInline):
    model = Realisation
    extra = 1


@admin.register(Artisan)
class ArtisanAdmin(admin.ModelAdmin):
    list_display = ("nom_commercial", "categorie", "gouvernorat", "telephone", "disponible", "est_verifie")
    list_filter = ("categorie", "gouvernorat", "disponible", "est_verifie")
    search_fields = ("nom_commercial", "telephone", "description")
    inlines = [RealisationInline]