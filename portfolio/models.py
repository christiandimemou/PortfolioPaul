from django.db import models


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