from django.contrib import admin
from .models import Profile
from .models import Project, JourneyItem, ContactMessage, ProfessionalExperience


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = (
        "first_name",
        "last_name",
        "profession",
        "city",
        "updated_at",
    )

    search_fields = (
        "first_name",
        "last_name",
        "profession",
        "email",
    )

    fieldsets = (
        (
            "Identité",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "profession",
                    "photo",
                )
            }
        ),

        (
            "Présentation",
            {
                "fields": (
                    "hero_title",
                    "short_description",
                )
            }
        ),

        (
            "Localisation et disponibilité",
            {
                "fields": (
                    "city",
                    "country",
                    "availability",
                )
            }
        ),

        (
            "Contact",
            {
                "fields": (
                    "email",
                    "phone_1",
                    "phone_2",
                )
            }
        ),

        (
            "Réseaux sociaux",
            {
                "fields": (
                    "linkedin",
                    "facebook",
                )
            }
        ),

        (
            "Documents",
            {
                "fields": (
                    "cv",
                )
            }
        ),
    )



@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "category",
        "client",
        "start_year",
        "end_year",
        "is_featured",
        "is_active",
        "order",
    )

    list_filter = (
        "category",
        "is_featured",
        "is_active",
    )

    search_fields = (
        "title",
        "client",
        "short_description",
        "description",
    )

    list_editable = (
        "is_featured",
        "is_active",
        "order",
    )

    prepopulated_fields = {
        "slug": ("title",),
    }

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Informations générales",
            {
                "fields": (
                    "title",
                    "slug",
                    "category",
                    "client",
                    "location",
                )
            }
        ),
        (
            "Présentation",
            {
                "fields": (
                    "short_description",
                    "description",
                    "image",
                )
            }
        ),
        (
            "Contenu détaillé",
            {
                "fields": (
                    "objectives",
                    "achievements",
                    "results",
                )
            }
        ),
        (
            "Période et publication",
            {
                "fields": (
                    "start_year",
                    "end_year",
                    "is_featured",
                    "is_active",
                    "order",
                )
            }
        ),
        (
            "Historique",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            }
        ),
    )


@admin.register(JourneyItem)
class JourneyItemAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "organization",
        "start_date",
        "end_date",
        "is_current",
        "is_active",
        "order",
    )

    list_filter = (
        "category",
        "is_current",
        "is_active",
    )

    search_fields = (
        "title",
        "organization",
        "location",
        "description",
        "skills",
    )

    list_editable = (
        "is_active",
        "order",
    )

    list_per_page = 20

    date_hierarchy = "start_date"

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Informations générales",
            {
                "fields": (
                    "category",
                    "title",
                    "organization",
                    "location",
                )
            },
        ),
        (
            "Période",
            {
                "fields": (
                    "start_date",
                    "end_date",
                    "is_current",
                )
            },
        ),
        (
            "Contenu",
            {
                "fields": (
                    "description",
                    "skills",
                )
            },
        ),
        (
            "Publication",
            {
                "fields": (
                    "is_active",
                    "order",
                )
            },
        ),
        (
            "Historique",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )



@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "email",
        "subject",
        "is_read",
        "created_at",
    )

    list_filter = (
        "subject",
        "is_read",
        "created_at",
    )

    search_fields = (
        "name",
        "email",
        "phone",
        "message",
    )

    list_editable = ("is_read",)
    list_per_page = 25
    date_hierarchy = "created_at"

    readonly_fields = ("created_at",)

    fieldsets = (
        (
            "Coordonnées",
            {
                "fields": (
                    "name",
                    "email",
                    "phone",
                )
            },
        ),
        (
            "Contenu du message",
            {
                "fields": (
                    "subject",
                    "message",
                )
            },
        ),
        (
            "Suivi",
            {
                "fields": (
                    "is_read",
                    "created_at",
                )
            },
        ),
    )



@admin.register(ProfessionalExperience)
class ProfessionalExperienceAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "company",
        "domain",
        "start_date",
        "end_date",
        "is_current",
        "is_active",
        "order",
    )

    list_filter = (
        "domain",
        "is_current",
        "is_active",
    )

    search_fields = (
        "title",
        "company",
        "domain",
        "description",
        "skills",
    )

    list_editable = (
        "is_current",
        "is_active",
        "order",
    )

    list_per_page = 20

    fieldsets = (
        (
            "Informations professionnelles",
            {
                "fields": (
                    "title",
                    "company",
                    "status",
                    "domain",
                    "icon_class",
                )
            },
        ),
        (
            "Présentation de l'expérience",
            {
                "fields": (
                    "description",
                    "details_title",
                    "skills",
                )
            },
        ),
        (
            "Période d'exercice",
            {
                "fields": (
                    "start_date",
                    "end_date",
                    "is_current",
                )
            },
        ),
        (
            "Publication et classement",
            {
                "fields": (
                    "order",
                    "is_active",
                )
            },
        ),
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )
