from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from .models import Profile
from .models import Project, JourneyItem, ProfessionalExperience
from .forms import ContactForm


def home(request):
    profile = Profile.objects.first()

    context = {
        "profile": profile,
    }

    return render(request, "home.html", context)


def about(request):
    profile = Profile.objects.first()

    context = {
        "profile": profile,
    }

    return render(request, "about.html", context)



def experience(request):

    experiences = ProfessionalExperience.objects.filter(
        is_active=True
    )

    context = {
        "experiences": experiences,
    }

    return render(
        request,
        "experience.html",
        context,
    )




def expertise(request):
    profile = Profile.objects.first()

    context = {
        "profile": profile,
    }

    return render(request, "expertise.html", context)



def services(request):
    profile = Profile.objects.first()

    context = {
        "profile": profile,
    }

    return render(request, "services.html", context)


def projects(request):
    selected_category = request.GET.get("categorie", "tous")

    project_list = Project.objects.filter(is_active=True)

    valid_categories = {
        choice[0] for choice in Project.CATEGORY_CHOICES
    }

    if selected_category in valid_categories:
        project_list = project_list.filter(
            category=selected_category
        )
    else:
        selected_category = "tous"

    context = {
        "projects": project_list,
        "selected_category": selected_category,
        "categories": Project.CATEGORY_CHOICES,
    }

    return render(request, "projects.html", context)


def project_detail(request, slug):
    project = get_object_or_404(
        Project,
        slug=slug,
        is_active=True,
    )

    return render(
        request,
        "project_detail.html",
        {"project": project},
    )


def parcours(request):
    parcours_items = JourneyItem.objects.filter(is_active=True)
    profile = Profile.objects.first()

    context = {
        "profile": profile,
        "formations": parcours_items.filter(category="formation"),
        "experiences": parcours_items.filter(category="experience"),
        "engagements": parcours_items.filter(category="engagement"),
        "certifications": parcours_items.filter(category="certification"),
    }

    return render(request, "parcours.html", context)


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Votre message a bien été enregistré. "
                "Merci pour votre prise de contact !",
            )
            return redirect("contact")
    else:
        form = ContactForm()

    return render(
        request,
        "contact.html",
        {"form": form},
    )



