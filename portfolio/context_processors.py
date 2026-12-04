from django.utils.functional import SimpleLazyObject

from .models import Profile, SocialAccount


def site_profile(request):
    """Rend le profil et les réseaux personnels disponibles dans tous les templates.

    Les requêtes ne sont exécutées que si un template utilise réellement
    ces variables, et une seule fois par page.
    """
    return {
        "profile": SimpleLazyObject(lambda: Profile.objects.first()),
        "social_links": SimpleLazyObject(
            lambda: list(SocialAccount.objects.visible().filter(is_managed=False))
        ),
    }
