from django.db import models
from django.urls import reverse
from django.utils.text import slugify



class Profile(models.Model):
    first_name = models.CharField(
        max_length=100,
        verbose_name="Prénom"
    )

    last_name = models.CharField(
        max_length=100,
        verbose_name="Nom"
    )

    profession = models.CharField(
        max_length=200,
        verbose_name="Profession / domaine"
    )

    hero_title = models.CharField(
        max_length=300,
        verbose_name="Titre principal"
    )

    short_description = models.TextField(
        verbose_name="Petite description"
    )

    city = models.CharField(
        max_length=100,
        default="Yaoundé",
        verbose_name="Ville"
    )

    country = models.CharField(
        max_length=100,
        default="Cameroun",
        verbose_name="Pays"
    )

    availability = models.CharField(
        max_length=200,
        default="Disponible pour collaborations & opportunités",
        verbose_name="Disponibilité"
    )

    email = models.EmailField(
        blank=True,
        verbose_name="Adresse e-mail"
    )

    phone_1 = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Téléphone 1"
    )

    phone_2 = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Téléphone 2"
    )

    linkedin = models.URLField(
        blank=True,
        verbose_name="LinkedIn"
    )

    facebook = models.URLField(
        blank=True,
        verbose_name="Facebook"
    )

    photo = models.ImageField(
        upload_to="profile/",
        blank=True,
        null=True,
        verbose_name="Photo professionnelle"
    )

    cv = models.FileField(
        upload_to="documents/",
        blank=True,
        null=True,
        verbose_name="CV"
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "Profil"
        verbose_name_plural = "Profil"

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    

class Project(models.Model):

    CATEGORY_CHOICES = [
        ("communication", "Communication"),
        ("marketing", "Marketing"),
        ("digital", "Digital"),
        ("evenementiel", "Événementiel"),
    ]

    title = models.CharField(
        max_length=200,
        verbose_name="Titre du projet"
    )

    slug = models.SlugField(
        max_length=220,
        unique=True,
        blank=True,
        verbose_name="Identifiant URL"
    )

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        verbose_name="Catégorie"
    )

    short_description = models.CharField(
        max_length=350,
        verbose_name="Description courte"
    )

    description = models.TextField(
        verbose_name="Présentation détaillée"
    )

    image = models.ImageField(
        upload_to="projects/",
        verbose_name="Image principale"
    )

    client = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Organisation / client"
    )

    location = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Lieu"
    )

    start_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Année de début"
    )

    end_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Année de fin"
    )

    objectives = models.TextField(
        blank=True,
        verbose_name="Objectifs du projet"
    )

    achievements = models.TextField(
        blank=True,
        verbose_name="Réalisations"
    )

    results = models.TextField(
        blank=True,
        verbose_name="Résultats obtenus"
    )

    is_featured = models.BooleanField(
        default=False,
        verbose_name="Mettre en avant"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Afficher sur le site"
    )

    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Ordre d'affichage"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Dernière modification"
    )

    class Meta:
        ordering = ["order", "-created_at"]
        verbose_name = "Projet"
        verbose_name_plural = "Projets"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            candidate = base_slug
            counter = 2

            while Project.objects.filter(
                slug=candidate
            ).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{counter}"
                counter += 1

            self.slug = candidate

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse(
            "project_detail",
            kwargs={"slug": self.slug}
        )

    def __str__(self):
        return self.title