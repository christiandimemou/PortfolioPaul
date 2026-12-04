from django.contrib import admin
from django.shortcuts import redirect
from django.utils.html import format_html

from .models import (
    ContactMessage,
    ContactSettings,
    Expertise,
    JourneyItem,
    KeyFact,
    ProfessionalExperience,
    Profile,
    Project,
    ProjectCategory,
    ProjectImage,
    Service,
    SocialAccount,
    Strength,
    Tool,
)


admin.site.site_header = "Portfolio · Administration"
admin.site.site_title = "Administration du portfolio"
admin.site.index_title = "Gestion du contenu du site"


TIMESTAMPS = ("created_at", "updated_at")

HISTORY_FIELDSET = (
    "Historique",
    {"fields": TIMESTAMPS, "classes": ("collapse",)},
)


def icon_preview(icon_class):
    if not icon_class:
        return "—"
    return format_html('<i class="{}" style="font-size:16px"></i>', icon_class)


class FontAwesomeAdminMixin:
    """Charge Font Awesome dans l'admin pour prévisualiser les icônes."""

    class Media:
        css = {
            "all": (
                "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.7.2/css/all.min.css",
            )
        }


class PublishableAdmin(FontAwesomeAdminMixin, admin.ModelAdmin):
    """Réglages communs des contenus ordonnés et publiables."""

    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    readonly_fields = TIMESTAMPS
    list_per_page = 30
    actions = ("publish", "unpublish")

    @admin.action(description="Afficher sur le site")
    def publish(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Masquer du site")
    def unpublish(self, request, queryset):
        queryset.update(is_active=False)

    @admin.display(description="Icône")
    def icon_display(self, obj):
        return icon_preview(getattr(obj, "icon", "") or getattr(obj, "icon_class", ""))


# =====================================================
# PROFIL (instance unique)
# =====================================================

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "profession", "email", "updated_at")

    fieldsets = (
        ("Identité", {
            "fields": ("first_name", "last_name", "profession", "tagline", "photo"),
        }),
        ("Accueil", {
            "fields": ("hero_title", "hero_title_accent", "short_description"),
        }),
        ("Fonctions mises en avant", {
            "description": "Affichées sur la carte du portrait de l'accueil.",
            "fields": (
                ("current_role", "current_organization"),
                ("secondary_role", "secondary_organization"),
            ),
        }),
        ("Page À propos", {
            "fields": ("about_title", "about_text"),
        }),
        ("Bloc « Pour un recruteur »", {
            "fields": ("recruiter_title", "recruiter_text"),
        }),
        ("Documents et référencement", {
            "description": (
                "E-mail, téléphones, adresse et disponibilité se gèrent dans "
                "la rubrique « Coordonnées »."
            ),
            "fields": ("cv", "meta_description"),
        }),
    )

    def has_add_permission(self, request):
        # Un seul profil pour tout le site.
        return not Profile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ContactSettings)
class ContactSettingsAdmin(admin.ModelAdmin):
    """Coordonnées affichées sur la page Contact, le pied de page et l'accueil."""

    fieldsets = (
        ("Moyens de contact", {
            "description": (
                "Affichés sur la page Contact et dans le pied de page. "
                "Les messages du formulaire sont aussi envoyés à cette adresse e-mail. "
                "Les réseaux sociaux se gèrent dans la rubrique « Réseaux sociaux »."
            ),
            "fields": ("email", "phone_1", "phone_2", "whatsapp"),
        }),
        ("Localisation", {
            "fields": ("address", "city", "country"),
        }),
        ("Disponibilité", {
            "description": "Affichée sur l'accueil et la page Contact.",
            "fields": ("is_available", "availability", "response_time"),
        }),
        ("Page Contact", {
            "fields": ("contact_title", "contact_title_accent", "contact_intro"),
        }),
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        # Une seule fiche : on l'ouvre directement.
        profile = Profile.objects.first()
        if profile is None:
            self.message_user(
                request,
                "Créez d'abord le profil pour pouvoir renseigner les coordonnées.",
                level="warning",
            )
            return redirect("admin:portfolio_profile_add")
        return redirect("admin:portfolio_contactsettings_change", profile.pk)


@admin.register(KeyFact)
class KeyFactAdmin(PublishableAdmin):
    list_display = ("label", "value", "detail", "order", "is_active")
    fields = ("label", "value", "detail", "order", "is_active")
    readonly_fields = ()


@admin.register(Strength)
class StrengthAdmin(PublishableAdmin):
    list_display = ("title", "icon_display", "order", "is_active")
    search_fields = ("title", "description")
    fieldsets = (
        (None, {"fields": ("title", "icon", "description")}),
        ("Publication", {"fields": ("order", "is_active")}),
        HISTORY_FIELDSET,
    )


# =====================================================
# EXPERTISE, SERVICES, OUTILS
# =====================================================

@admin.register(Expertise)
class ExpertiseAdmin(PublishableAdmin):
    list_display = ("title", "icon_display", "order", "is_active")
    search_fields = ("title", "description", "skills")
    fieldsets = (
        (None, {"fields": ("title", "icon", "description", "skills")}),
        ("Publication", {"fields": ("order", "is_active")}),
        HISTORY_FIELDSET,
    )


@admin.register(Service)
class ServiceAdmin(PublishableAdmin):
    list_display = ("title", "icon_display", "order", "is_active")
    search_fields = ("title", "description", "deliverables")
    fieldsets = (
        (None, {"fields": ("title", "icon", "description", "deliverables")}),
        ("Publication", {"fields": ("order", "is_active")}),
        HISTORY_FIELDSET,
    )


@admin.register(Tool)
class ToolAdmin(PublishableAdmin):
    list_display = ("name", "icon_display", "order", "is_active")
    fields = ("name", "icon", "order", "is_active")
    readonly_fields = ()


@admin.register(SocialAccount)
class SocialAccountAdmin(PublishableAdmin):
    list_display = ("display_label", "platform", "is_managed", "url", "order", "is_active")
    list_filter = ("platform", "is_managed", "is_active")
    fields = ("platform", "label", "url", "is_managed", "order", "is_active")
    readonly_fields = ()


# =====================================================
# EXPÉRIENCE ET PARCOURS
# =====================================================

@admin.register(ProfessionalExperience)
class ProfessionalExperienceAdmin(PublishableAdmin):
    list_display = ("title", "company", "domain", "period", "is_current", "order", "is_active")
    list_filter = ("is_current", "is_active")
    list_editable = ("is_current", "order", "is_active")
    search_fields = ("title", "company", "domain", "description", "skills")
    fieldsets = (
        ("Poste", {
            "fields": ("title", "company", "location", "domain", "status", "icon_class"),
        }),
        ("Période", {"fields": ("start_date", "end_date", "is_current")}),
        ("Contenu", {"fields": ("description", "skills")}),
        ("Publication", {"fields": ("order", "is_active")}),
        HISTORY_FIELDSET,
    )

    @admin.display(description="Période")
    def period(self, obj):
        return obj.period or "—"


@admin.register(JourneyItem)
class JourneyItemAdmin(PublishableAdmin):
    list_display = ("title", "category", "organization", "period_years", "order", "is_active")
    list_filter = ("category", "is_current", "is_active")
    search_fields = ("title", "organization", "location", "description", "skills")
    fieldsets = (
        ("Informations générales", {
            "fields": ("category", "title", "organization", "location"),
        }),
        ("Période", {"fields": ("start_date", "end_date", "is_current")}),
        ("Contenu", {"fields": ("description", "skills")}),
        ("Publication", {"fields": ("order", "is_active")}),
        HISTORY_FIELDSET,
    )

    @admin.display(description="Période")
    def period_years(self, obj):
        return obj.period_years or "—"


# =====================================================
# PROJETS
# =====================================================

@admin.register(ProjectCategory)
class ProjectCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "project_count", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Projets")
    def project_count(self, obj):
        return obj.projects.count()


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1
    fields = ("image", "caption", "order")


@admin.register(Project)
class ProjectAdmin(PublishableAdmin):
    list_display = (
        "title", "category", "client", "period",
        "is_featured", "is_active", "order",
    )
    list_filter = ("category", "is_featured", "is_active")
    list_editable = ("is_featured", "is_active", "order")
    list_select_related = ("category",)
    search_fields = ("title", "client", "short_description", "description", "tags")
    prepopulated_fields = {"slug": ("title",)}
    inlines = (ProjectImageInline,)
    fieldsets = (
        ("Informations générales", {
            "fields": ("title", "slug", "category", "tags", "client", "location"),
        }),
        ("Présentation", {
            "fields": ("short_description", "description", "image", "external_url"),
        }),
        ("Contenu détaillé", {
            "fields": ("objectives", "achievements", "results"),
        }),
        ("Période et publication", {
            "fields": (("start_year", "end_year"), "is_featured", "is_active", "order"),
        }),
        HISTORY_FIELDSET,
    )

    @admin.display(description="Période")
    def period(self, obj):
        return obj.period or "—"


# =====================================================
# MESSAGES
# =====================================================

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "is_read", "created_at")
    list_filter = ("subject", "is_read", "created_at")
    search_fields = ("name", "email", "phone", "message")
    list_editable = ("is_read",)
    list_per_page = 25
    date_hierarchy = "created_at"
    readonly_fields = ("name", "email", "phone", "subject", "message", "created_at")
    actions = ("mark_as_read", "mark_as_unread")
    fieldsets = (
        ("Coordonnées", {"fields": ("name", "email", "phone")}),
        ("Message", {"fields": ("subject", "message")}),
        ("Suivi", {"fields": ("is_read", "created_at")}),
    )

    def has_add_permission(self, request):
        # Les messages proviennent uniquement du formulaire du site.
        return False

    def change_view(self, request, object_id, form_url="", extra_context=None):
        # Ouvrir un message le marque automatiquement comme lu.
        ContactMessage.objects.filter(pk=object_id, is_read=False).update(is_read=True)
        return super().change_view(request, object_id, form_url, extra_context)

    @admin.action(description="Marquer comme lu")
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)

    @admin.action(description="Marquer comme non lu")
    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
