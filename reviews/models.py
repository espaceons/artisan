# reviews/models.py
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from artisans.models import Artisan


class Review(models.Model):
    artisan = models.ForeignKey(Artisan, on_delete=models.CASCADE, related_name="reviews")
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews",
    )
    nom_client = models.CharField(max_length=100, blank=True, verbose_name="Votre nom")
    note = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    commentaire = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["artisan", "auteur"],
                condition=Q(auteur__isnull=False),
                name="unique_authenticated_review_per_artisan",
            )
        ]

    @property
    def nom_affiche(self):
        if self.auteur:
            return self.auteur.username
        return self.nom_client or "Client"

    def __str__(self):
        return f"{self.note}/5 - {self.artisan.nom_commercial} ({self.nom_affiche})"