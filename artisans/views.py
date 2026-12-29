from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Q, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from reviews.forms import ReviewForm
from .forms import ArtisanForm, RealisationForm
from .models import Artisan, Categorie, Gouvernorat, Realisation
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Delegation


from django.db.models import Avg, Count

@login_required
def artisan_dashboard_view(request):
    artisan = (
        Artisan.objects.filter(user=request.user)
        .select_related("categorie", "gouvernorat", "delegation")
        .first()
    )

    if not artisan:
        messages.warning(
            request,
            "Complétez d'abord votre fiche artisan pour accéder à votre tableau de bord.",
        )
        return redirect("artisans:register_artisan")

    reviews_qs = artisan.reviews.select_related("auteur").order_by("-created_at")
    stats = reviews_qs.aggregate(
        avg_note=Avg("note"),
        total_avis=Count("id"),
    )
    total_avis = stats["total_avis"] or 0
    avg_note = stats["avg_note"]

    # Répartition des notes de 5 à 1 étoiles
    raw_counts = dict(reviews_qs.values_list("note").annotate(c=Count("id")))
    rating_breakdown = []
    for star in range(5, 0, -1):
        count = raw_counts.get(star, 0)
        percent = round((count / total_avis) * 100) if total_avis > 0 else 0
        rating_breakdown.append({
            "star": star,
            "count": count,
            "percent": percent,
        })

    # Filtre optionnel des avis par note (?note=1..5)
    selected_note = request.GET.get("note", "").strip()
    if selected_note in {"1", "2", "3", "4", "5"}:
        filtered_reviews = reviews_qs.filter(note=int(selected_note))
    else:
        selected_note = ""
        filtered_reviews = reviews_qs

    recent_reviews = filtered_reviews[:10]
    nb_realisations = artisan.realisations.count()

    # Taux de complétude de la fiche artisan
    checks = [
        bool(artisan.nom_commercial),
        bool(artisan.categorie_id),
        bool(artisan.gouvernorat_id and artisan.delegation_id),
        bool(artisan.telephone),
        bool(artisan.description and len(artisan.description.strip()) >= 20),
        bool(artisan.photo_profil),
        nb_realisations >= 1,
    ]
    completeness = round((sum(checks) / len(checks)) * 100)

    # Texte de localisation pour le lien Google Maps
    location_parts = [artisan.gouvernorat.nom]
    if artisan.delegation:
        location_parts.append(artisan.delegation.nom)
    location_parts.append("Tunisie")
    maps_query = " ".join(location_parts)

    return render(
        request,
        "artisans/dashboard.html",
        {
            "artisan": artisan,
            "avg_note": avg_note,
            "total_avis": total_avis,
            "nb_realisations": nb_realisations,
            "rating_breakdown": rating_breakdown,
            "recent_reviews": recent_reviews,
            "selected_note": selected_note,
            "completeness": completeness,
            "maps_query": maps_query,
        },
    )
    
def _get_artisan_for_user(request):
    """Retourne la fiche Artisan de l'utilisateur connecté ou None."""
    return Artisan.objects.filter(user=request.user).first()


SORT_OPTIONS = {
    "verifie": ["-est_verifie", "-note_moyenne", "-created_at"],
    "note": ["-note_moyenne", "-nb_avis", "-est_verifie"],
    "experience": ["-annees_experience", "-est_verifie"],
    "recent": ["-created_at"],
}


def home_view(request):
    # Si un artisan est connecté, il accède directement à son tableau de bord
    if request.user.is_authenticated and request.user.role == request.user.Role.ARTISAN:
        if Artisan.objects.filter(user=request.user).exists():
            return redirect("artisans:dashboard")
        return redirect("artisans:register_artisan")

    categories = Categorie.objects.all()
    gouvernorats = Gouvernorat.objects.all()
    artisans = (
        Artisan.objects.select_related("categorie", "gouvernorat", "delegation")
        .annotate(
            note_moyenne=Avg("reviews__note"),
            nb_avis=Count("reviews", distinct=True),
        )
    )

    q = request.GET.get("q", "").strip()
    cat_slug = request.GET.get("categorie", "").strip()
    gouv_id = request.GET.get("gouvernorat", "").strip()
    del_id = request.GET.get("delegation", "").strip()
    dispo = request.GET.get("disponible", "").strip()
    sort = request.GET.get("sort", "verifie").strip()

    if q:
        artisans = artisans.filter(
            Q(nom_commercial__icontains=q)
            | Q(description__icontains=q)
            | Q(categorie__nom__icontains=q)
            | Q(delegation__nom__icontains=q)
        )
    if cat_slug:
        artisans = artisans.filter(categorie__slug=cat_slug)
    if gouv_id.isdigit():
        artisans = artisans.filter(gouvernorat_id=int(gouv_id))
        delegations = Delegation.objects.filter(gouvernorat_id=int(gouv_id)).order_by("nom")
    else:
        gouv_id = ""
        delegations = Delegation.objects.none()

    if del_id.isdigit():
        artisans = artisans.filter(delegation_id=int(del_id))
    else:
        del_id = ""

    if dispo == "1":
        artisans = artisans.filter(disponible=True)

    order_by = SORT_OPTIONS.get(sort, SORT_OPTIONS["verifie"])
    artisans = artisans.order_by(*order_by)

    paginator = Paginator(artisans, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = {}
    for key, val in [
        ("q", q),
        ("categorie", cat_slug),
        ("gouvernorat", gouv_id),
        ("delegation", del_id),
        ("disponible", dispo),
        ("sort", sort if sort != "verifie" else ""),
    ]:
        if val:
            query_params[key] = val

    return render(
        request,
        "artisans/home.html",
        {
            "categories": categories,
            "gouvernorats": gouvernorats,
            "delegations": delegations,
            "page_obj": page_obj,
            "artisans": page_obj.object_list,
            "total_count": paginator.count,
            "query_string": urlencode(query_params),
            "filters": {
                "q": q,
                "categorie": cat_slug,
                "gouvernorat": gouv_id,
                "delegation": del_id,
                "disponible": dispo,
                "sort": sort,
            },
        },
    )


def artisan_detail_view(request, pk):
    # Si un artisan est connecté, il ne peut consulter que sa propre fiche
    if request.user.is_authenticated and request.user.role == request.user.Role.ARTISAN:
        mon_artisan = Artisan.objects.filter(user=request.user).first()
        if not mon_artisan:
            messages.warning(request, "Complétez d'abord votre fiche artisan.")
            return redirect("artisans:register_artisan")
        if mon_artisan.pk != pk:
            messages.warning(request, "Vous ne pouvez consulter que votre propre fiche.")
            return redirect("artisans:detail", pk=mon_artisan.pk)

    artisan = get_object_or_404(
        Artisan.objects.select_related("categorie", "gouvernorat", "delegation")
        .prefetch_related("realisations", "reviews__auteur"),
        pk=pk,
    )
    avg_note = artisan.reviews.aggregate(moy=Avg("note"))["moy"]
    review_form = ReviewForm()
    return render(
        request,
        "artisans/detail.html",
        {"artisan": artisan, "avg_note": avg_note, "review_form": review_form},
    )


@login_required
def register_artisan_view(request):
    existing = _get_artisan_for_user(request)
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
def mes_realisations_view(request):
    artisan = _get_artisan_for_user(request)
    if not artisan:
        messages.warning(request, "Complétez d'abord votre fiche artisan pour ajouter des photos.")
        return redirect("artisans:register_artisan")

    form = RealisationForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        realisation = form.save(commit=False)
        realisation.artisan = artisan
        realisation.save()
        messages.success(request, "Réalisation ajoutée à votre galerie.")
        return redirect("artisans:mes_realisations")

    realisations = artisan.realisations.order_by("-id")
    return render(
        request,
        "artisans/mes_realisations.html",
        {
            "artisan": artisan,
            "form": form,
            "realisations": realisations,
        },
    )


@login_required
def add_realisation_view(request):
    return mes_realisations_view(request)


@login_required
@require_POST
def delete_realisation_view(request, pk):
    artisan = _get_artisan_for_user(request)
    if not artisan:
        return redirect("artisans:register_artisan")

    realisation = get_object_or_404(Realisation, pk=pk, artisan=artisan)
    realisation.delete()
    messages.success(request, "Réalisation supprimée.")
    return redirect("artisans:mes_realisations")






def delegations_api_view(request):
    gouv_id = request.GET.get("gouvernorat", "").strip()
    if not gouv_id.isdigit():
        return JsonResponse({"delegations": []})

    delegations = list(
        Delegation.objects.filter(gouvernorat_id=int(gouv_id))
        .order_by("nom")
        .values("id", "nom")
    )
    return JsonResponse({"delegations": delegations})

@login_required
@require_POST
def toggle_disponible_view(request):
    artisan = get_object_or_404(Artisan, user=request.user)
    artisan.disponible = not artisan.disponible
    artisan.save(update_fields=["disponible"])
    etat = "disponible" if artisan.disponible else "indisponible"
    messages.success(request, f"Votre statut est maintenant marqué comme {etat}.")
    return redirect("artisans:dashboard")




from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import AdminArtisanForm, AdminUserForm

User = get_user_model()


def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


@user_passes_test(is_admin)
def admin_hub_view(request):
    users_qs = User.objects.all().order_by("-date_joined")
    artisans_qs = (
        Artisan.objects.select_related("user", "categorie", "gouvernorat", "delegation")
        .annotate(note_moyenne=Avg("reviews__note"), nb_avis=Count("reviews", distinct=True))
        .order_by("-id")
    )

    tab = request.GET.get("tab", "artisans")
    q = request.GET.get("q", "").strip()
    role = request.GET.get("role", "").strip()

    if tab == "users":
        if q:
            users_qs = users_qs.filter(
                Q(username__icontains=q)
                | Q(email__icontains=q)
                | Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
            )
        if role:
            users_qs = users_qs.filter(role=role)
    else:
        if q:
            artisans_qs = artisans_qs.filter(
                Q(nom_commercial__icontains=q)
                | Q(user__username__icontains=q)
                | Q(telephone__icontains=q)
                | Q(gouvernorat__nom__icontains=q)
            )

    stats = {
        "total_users": User.objects.count(),
        "total_clients": User.objects.filter(role="client").count(),
        "total_artisans": Artisan.objects.count(),
        "artisans_verifies": Artisan.objects.filter(est_verifie=True).count(),
    }

    return render(
        request,
        "artisans/admin_panel/hub.html",
        {
            "tab": tab,
            "q": q,
            "role": role,
            "stats": stats,
            "users_list": users_qs,
            "artisans_list": artisans_qs,
        },
    )


@user_passes_test(is_admin)
def admin_user_edit_view(request, pk):
    target_user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = AdminUserForm(request.POST, instance=target_user)
        if form.is_valid():
            form.save()
            messages.success(request, f"Utilisateur « {target_user.username} » mis à jour.")
            return redirect("/admin-panel/?tab=users")
    else:
        form = AdminUserForm(instance=target_user)

    return render(
        request,
        "artisans/admin_panel/form.html",
        {
            "title": f"Modifier l'utilisateur : {target_user.username}",
            "form": form,
            "back_url": "/admin-panel/?tab=users",
        },
    )


@user_passes_test(is_admin)
@require_POST
def admin_user_delete_view(request, pk):
    target_user = get_object_or_404(User, pk=pk)
    if target_user == request.user:
        messages.error(request, "Vous ne pouvez pas supprimer votre propre compte administrateur.")
    else:
        username = target_user.username
        target_user.delete()
        messages.success(request, f"Utilisateur « {username} » supprimé.")
    return redirect("/admin-panel/?tab=users")


@user_passes_test(is_admin)
def admin_artisan_edit_view(request, pk):
    artisan = get_object_or_404(Artisan, pk=pk)
    if request.method == "POST":
        form = AdminArtisanForm(request.POST, request.FILES, instance=artisan)
        if form.is_valid():
            form.save()
            messages.success(request, f"Fiche artisan « {artisan.nom_commercial} » mise à jour.")
            return redirect("/admin-panel/?tab=artisans")
    else:
        form = AdminArtisanForm(instance=artisan)

    return render(
        request,
        "artisans/admin_panel/form.html",
        {
            "title": f"Modifier l'artisan : {artisan.nom_commercial}",
            "form": form,
            "back_url": "/admin-panel/?tab=artisans",
        },
    )


@user_passes_test(is_admin)
@require_POST
def admin_artisan_toggle_verify_view(request, pk):
    artisan = get_object_or_404(Artisan, pk=pk)
    artisan.est_verifie = not artisan.est_verifie
    artisan.save(update_fields=["est_verifie"])
    messages.success(request, f"Statut vérifié mis à jour pour {artisan.nom_commercial}.")
    return redirect("/admin-panel/?tab=artisans")


@user_passes_test(is_admin)
@require_POST
def admin_artisan_delete_view(request, pk):
    artisan = get_object_or_404(Artisan, pk=pk)
    nom = artisan.nom_commercial
    artisan.delete()
    messages.success(request, f"Fiche artisan « {nom} » supprimée.")
    return redirect("/admin-panel/?tab=artisans")

from django.contrib.auth.forms import AdminPasswordChangeForm


@user_passes_test(is_admin)
def admin_user_password_view(request, pk):
    target_user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = AdminPasswordChangeForm(target_user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f"Mot de passe mis à jour pour « {target_user.username} ».",
            )
            return redirect("/admin-panel/?tab=users")
    else:
        form = AdminPasswordChangeForm(target_user)

    return render(
        request,
        "artisans/admin_panel/form.html",
        {
            "title": f"Réinitialiser le mot de passe : {target_user.username}",
            "form": form,
            "back_url": "/admin-panel/?tab=users",
        },
    )