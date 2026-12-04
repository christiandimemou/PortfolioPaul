import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ContactForm
from .models import (
    ContactMessage,
    Expertise,
    JourneyItem,
    KeyFact,
    ProfessionalExperience,
    Profile,
    Project,
    ProjectCategory,
    Service,
    SocialAccount,
    Strength,
    Tool,
)

# `profile` et `social_links` sont injectés dans tous les templates par
# portfolio.context_processors.site_profile.

logger = logging.getLogger(__name__)

HOME_PREVIEW_LIMIT = 3


def home(request):
    projects = Project.objects.visible().select_related("category")
    featured = list(projects.filter(is_featured=True)[:HOME_PREVIEW_LIMIT])

    context = {
        "key_facts": KeyFact.objects.visible(),
        "expertises": Expertise.objects.visible(),
        "experiences": ProfessionalExperience.objects.visible()[:HOME_PREVIEW_LIMIT],
        "featured_projects": featured or projects[:HOME_PREVIEW_LIMIT],
    }
    return render(request, "home.html", context)


def about(request):
    context = {
        "key_facts": KeyFact.objects.visible(),
        "strengths": Strength.objects.visible(),
    }
    return render(request, "about.html", context)


def experience(request):
    experiences = ProfessionalExperience.objects.visible()
    return render(request, "experience.html", {"experiences": experiences})


def expertise(request):
    context = {
        "expertises": Expertise.objects.visible(),
        "tools": Tool.objects.visible(),
    }
    return render(request, "expertise.html", context)


def services(request):
    return render(request, "services.html", {"services": Service.objects.visible()})


def projects(request):
    project_list = Project.objects.visible().select_related("category")

    # Seules les catégories contenant au moins un projet publié sont proposées.
    categories = ProjectCategory.objects.filter(
        projects__is_active=True
    ).distinct()

    selected = request.GET.get("categorie", "")
    if selected and categories.filter(slug=selected).exists():
        project_list = project_list.filter(category__slug=selected)
    else:
        selected = ""

    context = {
        "projects": project_list,
        "categories": categories,
        "selected_category": selected,
    }
    return render(request, "projects.html", context)


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.visible().select_related("category"),
        slug=slug,
    )

    # Projets précédent / suivant dans l'ordre d'affichage du site.
    ordered = list(Project.objects.visible().only("pk", "title", "slug"))
    index = next(i for i, p in enumerate(ordered) if p.pk == project.pk)

    context = {
        "project": project,
        "gallery": project.gallery.all(),
        "previous_project": ordered[index - 1] if index > 0 else None,
        "next_project": ordered[index + 1] if index + 1 < len(ordered) else None,
    }
    return render(request, "project_detail.html", context)


def parcours(request):
    # Une seule requête, puis répartition par catégorie.
    grouped = {key: [] for key, _ in JourneyItem.CATEGORY_CHOICES}
    for item in JourneyItem.objects.visible():
        grouped.setdefault(item.category, []).append(item)

    context = {
        "formations": grouped["formation"],
        "certifications": grouped["certification"],
        "engagements": grouped["engagement"],
    }
    return render(request, "parcours.html", context)


def _notify_owner(contact_message):
    """Prévient le propriétaire du site par e-mail (sans bloquer le visiteur)."""
    profile = Profile.objects.first()
    if not profile or not profile.email:
        return

    body = (
        f"Nouveau message reçu depuis le portfolio.\n\n"
        f"Nom : {contact_message.name}\n"
        f"E-mail : {contact_message.email}\n"
        f"Téléphone : {contact_message.phone or '—'}\n"
        f"Objet : {contact_message.get_subject_display()}\n\n"
        f"{contact_message.message}\n"
    )
    email = EmailMessage(
        subject=f"[Portfolio] {contact_message.get_subject_display()} — {contact_message.name}",
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[profile.email],
        reply_to=[contact_message.email],
    )
    try:
        email.send()
    except Exception:  # noqa: BLE001 — l'envoi ne doit jamais casser le formulaire
        logger.exception("Échec de l'envoi de la notification de contact.")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_message = form.save()
            _notify_owner(contact_message)
            messages.success(
                request,
                "Merci ! Votre message a bien été envoyé. "
                "Je vous réponds dans les meilleurs délais.",
            )
            return redirect(reverse("contact") + "#formulaire")
    else:
        initial = {}
        subject = request.GET.get("objet")
        if subject in dict(ContactMessage.SUBJECT_CHOICES):
            initial["subject"] = subject

        service = Service.objects.visible().filter(pk=request.GET.get("service") or 0).first()
        if service:
            initial["subject"] = "projet"
            initial["message"] = f"Bonjour, je souhaite échanger au sujet du service « {service.title} »."

        form = ContactForm(initial=initial)

    context = {
        "form": form,
        "managed_accounts": SocialAccount.objects.visible().filter(is_managed=True),
    }
    return render(request, "contact.html", context)
