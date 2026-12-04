from io import StringIO

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import (
    ContactMessage,
    Expertise,
    ProfessionalExperience,
    Profile,
    Project,
    ProjectCategory,
    Service,
)
from .utils import split_list


PAGES = ["home", "about", "experience", "expertise", "services", "projects", "parcours", "contact"]


class EmptySiteTests(TestCase):
    """Le site doit s'afficher même sans aucun contenu en base."""

    def test_all_pages_render_without_content(self):
        for name in PAGES:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)


class SeededSiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("charger_contenu", stdout=StringIO())

    def test_seed_loads_content(self):
        self.assertEqual(Profile.objects.count(), 1)
        self.assertEqual(Expertise.objects.count(), 6)
        self.assertEqual(Service.objects.count(), 9)
        self.assertEqual(ProfessionalExperience.objects.count(), 4)
        self.assertEqual(Project.objects.count(), 4)

    def test_seed_is_idempotent(self):
        call_command("charger_contenu", stdout=StringIO())
        self.assertEqual(Service.objects.count(), 9)

    def test_all_pages_render_with_content(self):
        for name in PAGES:
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "TAFEM")

    def test_home_shows_admin_content(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "qui font avancer les organisations.")
        self.assertContains(response, "Responsable Communication &amp; Marketing")
        self.assertContains(response, "YSEM Business Challenge")

    def test_project_filter_and_detail(self):
        response = self.client.get(reverse("projects"), {"categorie": "recherche"})
        self.assertContains(response, "MAPAN")
        self.assertNotContains(response, "YSEM Business Challenge")

        project = Project.objects.get(title="MAPAN · Urgent2K PLC")
        response = self.client.get(project.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Projet précédent")

    def test_hidden_project_returns_404(self):
        project = Project.objects.first()
        project.is_active = False
        project.save()
        self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 404)

    def test_service_link_prefills_contact_form(self):
        service = Service.objects.first()
        response = self.client.get(reverse("contact"), {"service": service.pk})
        self.assertContains(response, service.title)


class ContactFormTests(TestCase):
    def setUp(self):
        Profile.objects.create(
            first_name="Paul", last_name="TAFEM", profession="Communication",
            hero_title="Titre", short_description="Description",
            email="owner@example.com",
        )

    def valid_data(self, **extra):
        data = {
            "name": "Jean Dupont",
            "email": "jean@example.com",
            "phone": "",
            "subject": "projet",
            "message": "Bonjour, j'ai un projet.",
            "website": "",
        }
        data.update(extra)
        return data

    def test_valid_message_is_saved_and_owner_notified(self):
        response = self.client.post(reverse("contact"), self.valid_data())
        self.assertRedirects(response, reverse("contact") + "#formulaire", fetch_redirect_response=False)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["owner@example.com"])
        self.assertEqual(mail.outbox[0].reply_to, ["jean@example.com"])

    def test_honeypot_blocks_bots(self):
        response = self.client.post(reverse("contact"), self.valid_data(website="spam"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)


class ModelTests(TestCase):
    def test_split_list(self):
        self.assertEqual(split_list("A\n\n- B\n• C"), ["A", "B", "C"])
        self.assertEqual(split_list("A, B, C"), ["A", "B", "C"])
        self.assertEqual(split_list(""), [])

    def test_project_slug_is_unique(self):
        category = ProjectCategory.objects.create(name="Digital", slug="digital")
        first = Project.objects.create(title="Site web", category=category, short_description="x", description="x")
        second = Project.objects.create(title="Site web", category=category, short_description="x", description="x")
        self.assertEqual(first.slug, "site-web")
        self.assertEqual(second.slug, "site-web-2")


class AdminTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_superuser("admin", "admin@example.com", "pass")
        self.client.force_login(user)

    def test_admin_pages_load(self):
        call_command("charger_contenu", stdout=StringIO())
        for model in ("profile", "keyfact", "strength", "expertise", "service", "tool",
                      "socialaccount", "professionalexperience", "journeyitem",
                      "projectcategory", "project", "contactmessage"):
            with self.subTest(model=model):
                url = reverse(f"admin:portfolio_{model}_changelist")
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_only_one_profile_can_be_created(self):
        url = reverse("admin:portfolio_profile_add")
        self.assertEqual(self.client.get(url).status_code, 200)
        Profile.objects.create(
            first_name="P", last_name="T", profession="x", hero_title="x", short_description="x",
        )
        self.assertEqual(self.client.get(url).status_code, 403)


class ContactSettingsAdminTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_superuser("admin", "admin@example.com", "pass")
        self.client.force_login(user)

    def test_without_profile_redirects_to_profile_creation(self):
        response = self.client.get(reverse("admin:portfolio_contactsettings_changelist"))
        self.assertRedirects(response, reverse("admin:portfolio_profile_add"))

    def test_edit_contact_details_from_admin(self):
        profile = Profile.objects.create(
            first_name="Paul", last_name="TAFEM", profession="x",
            hero_title="x", short_description="x",
        )
        change_url = reverse("admin:portfolio_contactsettings_change", args=[profile.pk])

        # La rubrique « Coordonnées » ouvre directement la fiche unique.
        response = self.client.get(reverse("admin:portfolio_contactsettings_changelist"))
        self.assertRedirects(response, change_url)

        response = self.client.post(change_url, {
            "email": "nouveau@example.com",
            "phone_1": "+237 600 000 000",
            "phone_2": "",
            "whatsapp": "+237 611 111 111",
            "address": "Bastos",
            "city": "Douala",
            "country": "Cameroun",
            "is_available": "on",
            "availability": "Disponible",
            "response_time": "Réponse sous 24 h",
            "contact_title": "Parlons de votre projet",
            "contact_title_accent": "Maintenant.",
            "contact_intro": "Texte d'introduction.",
        })
        self.assertEqual(response.status_code, 302)

        page = self.client.get(reverse("contact"))
        for text in ("nouveau@example.com", "+237 600 000 000", "https://wa.me/237611111111",
                     "Bastos", "Douala", "Réponse sous 24 h", "Parlons de votre projet"):
            self.assertContains(page, text)
