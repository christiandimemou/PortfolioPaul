from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.formats import date_format
from django.utils.text import slugify

from .utils import split_list


LIST_HELP = "Un élément par ligne."
ICON_HELP = (
    "Classe Font Awesome, par exemple « fa-solid fa-bullhorn ». "
    "Catalogue : fontawesome.com/icons"
)


# =====================================================
# BASES COMMUNES
# =====================================================

class PublishableQuerySet(models.QuerySet):
    def visible(self):
        return self.filter(is_active=True)


class Publishable(models.Model):
    """Champs de publication partagés par tous les contenus du site."""

    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Ordre d'affichage",
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Afficher sur le site",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Dernière modification",
    )

    objects = PublishableQuerySet.as_manager()

    class Meta:
        abstract = True
        ordering = ["order"]


class Period(models.Model):
    """Période (début / fin / en cours) partagée par l'expérience et le parcours."""

    start_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Date de début",
    )

    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Date de fin",
    )

    is_current = models.BooleanField(
        default=False,
        verbose_name="En cours actuellement",
    )

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError(
                {"end_date": "La date de fin doit être postérieure à la date de début."}
            )
        if self.is_current and self.end_date:
            raise ValidationError(
                {"end_date": "Laissez la date de fin vide pour un élément en cours."}
            )

    def _format_period(self, fmt):
        start = date_format(self.start_date, fmt) if self.start_date else ""
        if self.is_current:
            end = "Aujourd'hui"
        elif self.end_date:
            end = date_format(self.end_date, fmt)
        else:
            end = ""

        if start and end and start != end:
            return f"{start} — {end}"
        return start or end

    @property
    def period(self):
        """Exemple : « septembre 2023 — Aujourd'hui »."""
        return self._format_period("F Y")

    @property
    def period_years(self):
        """Exemple : « 2021 — 2023 »."""
        return self._format_period("Y")


# =====================================================
# PROFIL
# =====================================================

class Profile(models.Model):
    # Identité
    first_name = models.CharField(max_length=100, verbose_name="Prénom")
    last_name = models.CharField(max_length=100, verbose_name="Nom")
    profession = models.CharField(
        max_length=200,
        verbose_name="Domaines (sur-titre de l'accueil)",
        help_text="Exemple : Communication · Marketing · Publicité",
    )
    tagline = models.CharField(
        max_length=200,
        default="Communication · Marketing · Publicité",
        verbose_name="Signature courte",
        help_text="Affichée sous le nom (carte du portrait, pied de page).",
    )
    photo = models.ImageField(
        upload_to="profile/",
        blank=True,
        null=True,
        verbose_name="Photo professionnelle",
    )

    # Accueil
    hero_title = models.CharField(
        max_length=300,
        verbose_name="Titre principal",
        help_text="Exemple : Je transforme les idées en messages",
    )
    hero_title_accent = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Fin du titre (mise en couleur)",
        help_text="Exemple : qui font avancer les organisations.",
    )
    short_description = models.TextField(verbose_name="Description courte")

    # Fonctions mises en avant
    current_role = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Fonction principale",
    )
    current_organization = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Organisation (fonction principale)",
    )
    secondary_role = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Autre fonction",
    )
    secondary_organization = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Organisation (autre fonction)",
    )

    # À propos
    about_title = models.CharField(
        max_length=200,
        default="Une double culture : créative et analytique.",
        verbose_name="Titre de la présentation",
    )
    about_text = models.TextField(
        blank=True,
        verbose_name="Présentation",
        help_text="Séparez les paragraphes par une ligne vide.",
    )

    # Bloc recruteur
    recruiter_title = models.CharField(
        max_length=250,
        blank=True,
        verbose_name="Titre du bloc recruteur",
    )
    recruiter_text = models.TextField(
        blank=True,
        verbose_name="Texte du bloc recruteur",
    )

    # Localisation et disponibilité
    city = models.CharField(max_length=100, default="Yaoundé", verbose_name="Ville")
    country = models.CharField(max_length=100, default="Cameroun", verbose_name="Pays")
    is_available = models.BooleanField(
        default=True,
        verbose_name="Afficher la disponibilité",
    )
    availability = models.CharField(
        max_length=200,
        default="Disponible pour collaborations & opportunités",
        verbose_name="Disponibilité",
    )

    # Contact
    email = models.EmailField(blank=True, verbose_name="Adresse e-mail")
    phone_1 = models.CharField(max_length=30, blank=True, verbose_name="Téléphone 1")
    phone_2 = models.CharField(max_length=30, blank=True, verbose_name="Téléphone 2")
    whatsapp = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Numéro WhatsApp",
        help_text="Format international, par exemple +237 691 483 934.",
    )
    address = models.CharField(
        max_length=250,
        blank=True,
        verbose_name="Adresse précise",
        help_text="Facultatif. Exemple : Bastos, Yaoundé. La ville et le pays sont déjà affichés.",
    )
    response_time = models.CharField(
        max_length=120,
        blank=True,
        default="Réponse sous 24 à 48 h",
        verbose_name="Délai de réponse",
    )
    contact_title = models.CharField(
        max_length=200,
        default="Une opportunité, un projet ou une collaboration ?",
        verbose_name="Titre de la page Contact",
    )
    contact_title_accent = models.CharField(
        max_length=120,
        blank=True,
        default="Échangeons.",
        verbose_name="Fin du titre (mise en couleur)",
    )
    contact_intro = models.TextField(
        blank=True,
        default=(
            "Écrivez-moi via le formulaire ou directement par e-mail et téléphone. "
            "Je réponds rapidement."
        ),
        verbose_name="Texte d'introduction de la page Contact",
    )

    # Documents et référencement
    cv = models.FileField(upload_to="documents/", blank=True, null=True, verbose_name="CV")
    meta_description = models.CharField(
        max_length=160,
        blank=True,
        verbose_name="Description pour les moteurs de recherche",
        help_text="160 caractères maximum. Utilisée par Google et lors des partages.",
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profil"
        verbose_name_plural = "Profil"

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def initials(self):
        return f"{self.first_name[:1]}{self.last_name[:1]}".upper()

    @property
    def location(self):
        return " · ".join(part for part in (self.city, self.country) if part)

    @property
    def phones(self):
        return [phone for phone in (self.phone_1, self.phone_2) if phone]

    @property
    def whatsapp_url(self):
        digits = "".join(c for c in self.whatsapp if c.isdigit())
        return f"https://wa.me/{digits}" if digits else ""

    def about_paragraphs(self):
        return [p.strip() for p in self.about_text.split("\n\n") if p.strip()]


class ContactSettings(Profile):
    """Vue « Coordonnées » du profil : une entrée dédiée dans l'admin."""

    class Meta:
        proxy = True
        verbose_name = "Coordonnées"
        verbose_name_plural = "Coordonnées"


class KeyFact(Publishable):
    label = models.CharField(
        max_length=60,
        verbose_name="Libellé",
        help_text="Exemple : Formation",
    )
    value = models.CharField(
        max_length=80,
        verbose_name="Valeur",
        help_text="Exemple : Master II",
    )
    detail = models.CharField(
        max_length=120,
        blank=True,
        verbose_name="Précision",
        help_text="Exemple : Publicité & Marketing",
    )

    class Meta(Publishable.Meta):
        verbose_name = "Chiffre / repère clé"
        verbose_name_plural = "Repères clés"

    def __str__(self):
        return f"{self.label} : {self.value}"


class Strength(Publishable):
    title = models.CharField(max_length=120, verbose_name="Titre")
    icon = models.CharField(
        max_length=80,
        default="fa-solid fa-star",
        verbose_name="Icône",
        help_text=ICON_HELP,
    )
    description = models.TextField(verbose_name="Description")

    class Meta(Publishable.Meta):
        verbose_name = "Atout / approche"
        verbose_name_plural = "Atouts & approche"

    def __str__(self):
        return self.title


# =====================================================
# EXPERTISE, SERVICES, OUTILS
# =====================================================

class Expertise(Publishable):
    title = models.CharField(max_length=120, verbose_name="Domaine")
    icon = models.CharField(
        max_length=80,
        default="fa-solid fa-compass",
        verbose_name="Icône",
        help_text=ICON_HELP,
    )
    description = models.TextField(verbose_name="Description")
    skills = models.TextField(
        blank=True,
        verbose_name="Compétences",
        help_text=LIST_HELP,
    )

    class Meta(Publishable.Meta):
        verbose_name = "Domaine d'expertise"
        verbose_name_plural = "Expertises"

    def __str__(self):
        return self.title

    def skills_list(self):
        return split_list(self.skills)


class Service(Publishable):
    title = models.CharField(max_length=120, verbose_name="Service")
    icon = models.CharField(
        max_length=80,
        default="fa-solid fa-briefcase",
        verbose_name="Icône",
        help_text=ICON_HELP,
    )
    description = models.TextField(verbose_name="Description")
    deliverables = models.TextField(
        blank=True,
        verbose_name="Prestations incluses",
        help_text=LIST_HELP,
    )

    class Meta(Publishable.Meta):
        verbose_name = "Service"
        verbose_name_plural = "Services"

    def __str__(self):
        return self.title

    def deliverables_list(self):
        return split_list(self.deliverables)


class Tool(Publishable):
    name = models.CharField(max_length=80, verbose_name="Outil")
    icon = models.CharField(
        max_length=80,
        default="fa-solid fa-screwdriver-wrench",
        verbose_name="Icône",
        help_text=ICON_HELP,
    )

    class Meta(Publishable.Meta):
        verbose_name = "Outil numérique"
        verbose_name_plural = "Outils numériques"

    def __str__(self):
        return self.name


# =====================================================
# RÉSEAUX SOCIAUX
# =====================================================

class SocialAccount(Publishable):
    PLATFORM_CHOICES = [
        ("linkedin", "LinkedIn"),
        ("facebook", "Facebook"),
        ("instagram", "Instagram"),
        ("tiktok", "TikTok"),
        ("youtube", "YouTube"),
        ("x", "X (Twitter)"),
        ("whatsapp", "WhatsApp"),
        ("website", "Site web"),
    ]

    PLATFORM_ICONS = {
        "linkedin": "fa-brands fa-linkedin-in",
        "facebook": "fa-brands fa-facebook-f",
        "instagram": "fa-brands fa-instagram",
        "tiktok": "fa-brands fa-tiktok",
        "youtube": "fa-brands fa-youtube",
        "x": "fa-brands fa-x-twitter",
        "whatsapp": "fa-brands fa-whatsapp",
        "website": "fa-solid fa-globe",
    }

    platform = models.CharField(
        max_length=20,
        choices=PLATFORM_CHOICES,
        verbose_name="Plateforme",
    )
    label = models.CharField(
        max_length=120,
        blank=True,
        verbose_name="Nom affiché",
        help_text="Exemple : YSEM Yaoundé. Laisser vide pour afficher le nom de la plateforme.",
    )
    url = models.URLField(verbose_name="Lien")
    is_managed = models.BooleanField(
        default=False,
        verbose_name="Compte géré pour une organisation",
        help_text=(
            "Cochez pour une page que vous administrez (rubrique « Comptes & pages gérés »). "
            "Laissez décoché pour vos comptes personnels."
        ),
    )

    class Meta(Publishable.Meta):
        verbose_name = "Réseau social"
        verbose_name_plural = "Réseaux sociaux"

    def __str__(self):
        return self.display_label

    @property
    def icon(self):
        return self.PLATFORM_ICONS.get(self.platform, "fa-solid fa-link")

    @property
    def display_label(self):
        return self.label or self.get_platform_display()


# =====================================================
# EXPÉRIENCE ET PARCOURS
# =====================================================

class ProfessionalExperience(Period, Publishable):
    title = models.CharField(max_length=200, verbose_name="Intitulé du poste")
    company = models.CharField(max_length=200, verbose_name="Organisation / Entreprise")
    location = models.CharField(max_length=150, blank=True, verbose_name="Lieu")
    status = models.CharField(
        max_length=120,
        blank=True,
        verbose_name="Nature de la fonction",
        help_text="Exemple : Projet entrepreneurial. Laisser vide pour afficher la période.",
    )
    domain = models.CharField(
        max_length=150,
        verbose_name="Domaine",
        help_text="Exemple : Communication · Marketing",
    )
    icon_class = models.CharField(
        max_length=100,
        default="fa-solid fa-briefcase",
        verbose_name="Icône",
        help_text=ICON_HELP,
    )
    description = models.TextField(verbose_name="Description de l'expérience")
    skills = models.TextField(
        blank=True,
        verbose_name="Compétences mobilisées",
        help_text=LIST_HELP,
    )

    class Meta:
        ordering = ["order", "-start_date", "-created_at"]
        verbose_name = "Expérience professionnelle"
        verbose_name_plural = "Expériences professionnelles"

    def __str__(self):
        return f"{self.title} — {self.company}"

    def skills_list(self):
        return split_list(self.skills)


class JourneyItem(Period, Publishable):
    CATEGORY_CHOICES = [
        ("formation", "Formation académique"),
        ("certification", "Formation complémentaire / certification"),
        ("engagement", "Engagement & distinction"),
    ]

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        verbose_name="Catégorie",
    )
    title = models.CharField(max_length=200, verbose_name="Intitulé")
    organization = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Établissement ou organisation",
    )
    location = models.CharField(max_length=150, blank=True, verbose_name="Lieu")
    description = models.TextField(blank=True, verbose_name="Description")
    skills = models.TextField(
        blank=True,
        verbose_name="Compétences développées",
        help_text=LIST_HELP,
    )

    class Meta:
        ordering = ["order", "-start_date"]
        verbose_name = "Élément du parcours"
        verbose_name_plural = "Parcours"

    def __str__(self):
        if self.organization:
            return f"{self.title} — {self.organization}"
        return self.title

    def skills_list(self):
        return split_list(self.skills)


# =====================================================
# PROJETS
# =====================================================

class ProjectCategory(models.Model):
    name = models.CharField(max_length=80, verbose_name="Nom")
    slug = models.SlugField(max_length=90, unique=True, verbose_name="Identifiant URL")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre d'affichage")

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Catégorie de projet"
        verbose_name_plural = "Catégories de projets"

    def __str__(self):
        return self.name


class Project(Publishable):
    title = models.CharField(max_length=200, verbose_name="Titre du projet")
    slug = models.SlugField(
        max_length=220,
        unique=True,
        blank=True,
        verbose_name="Identifiant URL",
    )
    category = models.ForeignKey(
        ProjectCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="projects",
        verbose_name="Catégorie",
    )
    tags = models.TextField(
        blank=True,
        verbose_name="Mots-clés",
        help_text="Un par ligne. Exemple : Stratégie, Éducation.",
    )
    short_description = models.CharField(max_length=350, verbose_name="Description courte")
    description = models.TextField(verbose_name="Présentation détaillée")
    image = models.ImageField(
        upload_to="projects/",
        blank=True,
        verbose_name="Image principale",
    )
    client = models.CharField(max_length=150, blank=True, verbose_name="Organisation / client")
    location = models.CharField(max_length=150, blank=True, verbose_name="Lieu")
    start_year = models.PositiveIntegerField(null=True, blank=True, verbose_name="Année de début")
    end_year = models.PositiveIntegerField(null=True, blank=True, verbose_name="Année de fin")
    objectives = models.TextField(blank=True, verbose_name="Objectifs du projet")
    achievements = models.TextField(blank=True, verbose_name="Réalisations")
    results = models.TextField(blank=True, verbose_name="Résultats obtenus")
    external_url = models.URLField(
        blank=True,
        verbose_name="Lien externe",
        help_text="Site, publication ou campagne en ligne (facultatif).",
    )
    is_featured = models.BooleanField(
        default=False,
        verbose_name="Mettre en avant sur l'accueil",
    )

    class Meta:
        ordering = ["order", "-created_at"]
        verbose_name = "Projet"
        verbose_name_plural = "Projets"

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.start_year and self.end_year and self.end_year < self.start_year:
            raise ValidationError(
                {"end_year": "L'année de fin doit être postérieure à l'année de début."}
            )

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or "projet"
            candidate = base_slug
            counter = 2
            while Project.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base_slug}-{counter}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("project_detail", kwargs={"slug": self.slug})

    @property
    def period(self):
        if self.start_year and self.end_year and self.end_year != self.start_year:
            return f"{self.start_year} — {self.end_year}"
        return str(self.start_year or self.end_year or "")

    def tags_list(self):
        return split_list(self.tags)


class ProjectImage(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="gallery",
        verbose_name="Projet",
    )
    image = models.ImageField(upload_to="projects/gallery/", verbose_name="Image")
    caption = models.CharField(max_length=200, blank=True, verbose_name="Légende")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre d'affichage")

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "Image de la galerie"
        verbose_name_plural = "Galerie"

    def __str__(self):
        return self.caption or f"Image {self.pk}"


# =====================================================
# MESSAGES DE CONTACT
# =====================================================

class ContactMessage(models.Model):
    SUBJECT_CHOICES = [
        ("collaboration", "Collaboration professionnelle"),
        ("communication", "Communication et marketing"),
        ("projet", "Proposition de projet"),
        ("emploi", "Opportunité professionnelle"),
        ("autre", "Autre demande"),
    ]

    name = models.CharField(max_length=150, verbose_name="Nom complet")
    email = models.EmailField(verbose_name="Adresse e-mail")
    phone = models.CharField(max_length=30, blank=True, verbose_name="Téléphone")
    subject = models.CharField(
        max_length=30,
        choices=SUBJECT_CHOICES,
        verbose_name="Objet du message",
    )
    message = models.TextField(max_length=5000, verbose_name="Message")
    is_read = models.BooleanField(default=False, verbose_name="Message consulté")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de réception")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Message de contact"
        verbose_name_plural = "Messages de contact"

    def __str__(self):
        return f"{self.name} — {self.get_subject_display()}"
