from django.conf import settings
from django.db import models
from django.utils.text import slugify


class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    icone = models.CharField(max_length=50, default="bi-tools")

    class Meta:
        ordering = ["nom"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nom


class Gouvernorat(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class Delegation(models.Model):
    gouvernorat = models.ForeignKey(Gouvernorat, on_delete=models.CASCADE, related_name="delegations")
    nom = models.CharField(max_length=100)

    class Meta:
        ordering = ["nom"]
        unique_together = ("gouvernorat", "nom")

    def __str__(self):
        return f"{self.nom} ({self.gouvernorat.nom})"


class Artisan(models.Model):
    adresse_atelier = models.CharField(max_length=255, blank=True, verbose_name="Adresse de l'atelier")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="artisan_profile")
    nom_commercial = models.CharField(max_length=150)
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="artisans")
    gouvernorat = models.ForeignKey(Gouvernorat, on_delete=models.PROTECT, related_name="artisans")
    delegation = models.ForeignKey(Delegation, on_delete=models.SET_NULL, null=True, blank=True, related_name="artisans")
    telephone = models.CharField(max_length=20)
    whatsapp = models.CharField(max_length=20, blank=True)
    annees_experience = models.PositiveIntegerField(default=1)
    description = models.TextField()
    photo_profil = models.ImageField(upload_to="artisans/profils/", blank=True, null=True)
    disponible = models.BooleanField(default=True)
    est_verifie = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-est_verifie", "-created_at"]

    def __str__(self):
        return f"{self.nom_commercial} - {self.categorie.nom}"


class Realisation(models.Model):
    artisan = models.ForeignKey(Artisan, on_delete=models.CASCADE, related_name="realisations")
    image = models.ImageField(upload_to="artisans/realisations/")
    legende = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.legende or f"Réalisation #{self.pk}"