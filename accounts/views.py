from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from artisans.forms import ArtisanForm, RealisationForm
from artisans.models import Artisan

from .forms import ProfileForm, RegisterForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Compte créé avec succès.")
        if user.role == user.Role.ARTISAN:
            return redirect("artisans:register_artisan")
        return redirect("artisans:home")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile_view(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profil mis à jour.")
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"form": form})



@login_required
def register_artisan_view(request):
    existing = Artisan.objects.filter(user=request.user).first()
    form = ArtisanForm(request.POST or None, request.FILES or None, instance=existing)
    if request.method == "POST" and form.is_valid():
        artisan = form.save(commit=False)
        artisan.user = request.user
        artisan.save()
        if request.user.role != request.user.Role.ARTISAN:
            request.user.role = request.user.Role.ARTISAN
            request.user.save(update_fields=["role"])
        messages.success(request, "Fiche artisan enregistrée.")
        return redirect("artisans:detail", pk=artisan.pk)
    return render(request, "artisans/register_artisan.html", {"form": form})


@login_required
def add_realisation_view(request):
    artisan = Artisan.objects.filter(user=request.user).first()
    if not artisan:
        messages.warning(request, "Créez d'abord votre fiche artisan.")
        return redirect("artisans:register_artisan")
    form = RealisationForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        realisation = form.save(commit=False)
        realisation.artisan = artisan
        realisation.save()
        messages.success(request, "Réalisation ajoutée.")
        return redirect("artisans:detail", pk=artisan.pk)
    return render(request, "artisans/add_realisation.html", {"form": form})









@login_required
def after_login_view(request):
    if request.user.role == request.user.Role.ARTISAN:
        if Artisan.objects.filter(user=request.user).exists():
            return redirect("artisans:dashboard")
        return redirect("artisans:register_artisan")
    return redirect("artisans:home")