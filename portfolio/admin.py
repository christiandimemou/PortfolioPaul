from django.contrib import admin
from .models import Profile
from .models import Project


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
