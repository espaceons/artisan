# reviews/views.py
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from artisans.models import Artisan
from .forms import ReviewForm
from .models import Review
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST



def add_review_view(request, artisan_id):
    artisan = get_object_or_404(Artisan, pk=artisan_id)
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            if request.user.is_authenticated:
                Review.objects.update_or_create(
                    artisan=artisan,
                    auteur=request.user,
                    defaults={
                        "note": form.cleaned_data["note"],
                        "commentaire": form.cleaned_data["commentaire"],
                    },
                )
            else:
                nom = form.cleaned_data.get("nom_client", "").strip() or "Client"
                Review.objects.create(
                    artisan=artisan,
                    auteur=None,
                    nom_client=nom,
                    note=form.cleaned_data["note"],
                    commentaire=form.cleaned_data["commentaire"],
                )
            messages.success(request, "Votre avis a été enregistré.")
        else:
            messages.error(request, "Veuillez vérifier les champs de votre avis.")
    return redirect("artisans:detail", pk=artisan.pk)


@login_required
@require_POST
def delete_review_view(request, review_id):
    review = get_object_or_404(Review, pk=review_id, artisan__user=request.user)
    review.delete()
    messages.success(request, "L'avis client a été supprimé.")
    return redirect("artisans:dashboard")