from django.contrib import admin
from .models import Profile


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