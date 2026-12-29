# artisans/forms.py
from django import forms
from django.contrib.auth import get_user_model
from .models import Artisan, Delegation, Realisation

User = get_user_model()


class ArtisanForm(forms.ModelForm):
    class Meta:
        model = Artisan
        fields = [
            "nom_commercial",
            "categorie",
            "gouvernorat",
            "delegation",
            "telephone",
            "whatsapp",
            "annees_experience",
            "description",
            "photo_profil",
            "disponible",
        ]
        labels = {
            "nom_commercial": "Nom commercial / Nom complet",
            "categorie": "Métier / Catégorie",
            "gouvernorat": "Gouvernorat",
            "delegation": "Délégation",
            "telephone": "Téléphone",
            "whatsapp": "Numéro WhatsApp (format international)",
            "annees_experience": "Années d'expérience",
            "description": "Présentation de vos services",
            "photo_profil": "Photo de profil",
            "disponible": "Disponible immédiatement",
        }
        widgets = {
            "nom_commercial": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ex: Ahmed Plomberie Services",
                }
            ),
            "categorie": forms.Select(attrs={"class": "form-select"}),
            "gouvernorat": forms.Select(attrs={"class": "form-select"}),
            "delegation": forms.Select(attrs={"class": "form-select"}),
            "telephone": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: 50 123 456"}
            ),
            "whatsapp": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex: 21650123456"}
            ),
            "annees_experience": forms.NumberInput(
                attrs={"class": "form-control", "min": 0}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Décrivez vos spécialités, zones d'intervention, disponibilités...",
                }
            ),
            "photo_profil": forms.ClearableFileInput(
                attrs={"class": "form-control", "accept": "image/*"}
            ),
            "disponible": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Par défaut, aucune délégation tant que le gouvernorat n'est pas choisi
        self.fields["delegation"].queryset = Delegation.objects.none()

        if "gouvernorat" in self.data:
            try:
                gouv_id = int(self.data.get("gouvernorat"))
                self.fields["delegation"].queryset = Delegation.objects.filter(
                    gouvernorat_id=gouv_id
                ).order_by("nom")
            except (ValueError, TypeError):
                pass
        elif self.instance.pk and self.instance.gouvernorat_id:
            self.fields["delegation"].queryset = Delegation.objects.filter(
                gouvernorat_id=self.instance.gouvernorat_id
            ).order_by("nom")


class RealisationForm(forms.ModelForm):
    class Meta:
        model = Realisation
        fields = ["image", "legende"]
        labels = {
            "image": "Photo de la réalisation",
            "legende": "Légende (optionnel)",
        }
        widgets = {
            "image": forms.ClearableFileInput(
                attrs={"class": "form-control", "accept": "image/*"}
            ),
            "legende": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ex: Installation chauffe-eau solaire à Teboulba",
                }
            ),
        }


class AdminUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "role", "is_active", "is_staff"]
        labels = {
            "username": "Nom d'utilisateur",
            "email": "Adresse e-mail",
            "first_name": "Prénom",
            "last_name": "Nom",
            "role": "Rôle",
            "is_active": "Compte actif",
            "is_staff": "Accès administration (staff)",
        }
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "is_staff": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class AdminArtisanForm(ArtisanForm):
    class Meta(ArtisanForm.Meta):
        fields = ArtisanForm.Meta.fields + ["est_verifie"]
        labels = {
            **ArtisanForm.Meta.labels,
            "est_verifie": "Artisan vérifié",
        }
        widgets = {
            **ArtisanForm.Meta.widgets,
            "est_verifie": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }