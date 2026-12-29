# reviews/forms.py
from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["nom_client", "note", "commentaire"]
        widgets = {
            "nom_client": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Votre nom (ex: Sami, Amira...)",
                }
            ),
            "note": forms.Select(
                choices=[
                    (5, "5 — Excellent"),
                    (4, "4 — Très bien"),
                    (3, "3 — Bien"),
                    (2, "2 — Moyen"),
                    (1, "1 — Insuffisant"),
                ],
                attrs={"class": "form-select"},
            ),
            "commentaire": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Décrivez votre expérience avec cet artisan...",
                }
            ),
        }