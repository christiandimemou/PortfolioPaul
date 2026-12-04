"""Charge le contenu initial du portfolio (issu du cahier des charges).

    python manage.py charger_contenu            # remplit les rubriques vides
    python manage.py charger_contenu --remplacer  # remplace le contenu existant

Le profil n'est jamais écrasé : seuls ses champs vides sont complétés.
Les messages de contact ne sont jamais touchés.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from portfolio.models import (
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


PROFILE = {
    "first_name": "Paul",
    "last_name": "TAFEM",
    "profession": "Communication · Marketing · Publicité",
    "tagline": "Communication · Marketing · Publicité",
    "hero_title": "Je transforme les idées en messages",
    "hero_title_accent": "qui font avancer les organisations.",
    "short_description": (
        "Professionnel de la communication des organisations, de la publicité "
        "et du marketing, je conçois des stratégies, des campagnes et des "
        "expériences de marque pensées pour être comprises, mémorisées et activées."
    ),
    "current_role": "Responsable Communication & Marketing",
    "current_organization": "YSEM",
    "secondary_role": "Auditeur interne",
    "secondary_organization": "BANGE BANK Cameroun",
    "about_title": "Une double culture : créative et analytique.",
    "about_text": (
        "Je travaille à l'intersection de la communication, du marketing, "
        "de la publicité et de la stratégie.\n\n"
        "Mon parcours m'a conduit à concevoir des campagnes, piloter des prises "
        "de parole, accompagner des publics dans leur orientation, développer des "
        "projets événementiels et enseigner des compétences liées à la "
        "communication et au marketing.\n\n"
        "Mon expérience d'auditeur interne à BANGE BANK Cameroun complète cette "
        "approche par une culture de la méthode, du contrôle, de l'analyse et de la rigueur."
    ),
    "recruiter_title": "Vous cherchez quelqu'un qui sait penser une stratégie et la faire vivre ?",
    "recruiter_text": (
        "Mon profil combine communication, marketing, publicité, gestion de projet, "
        "pédagogie et culture analytique. Je peux intervenir aussi bien sur la "
        "réflexion que sur l'exécution."
    ),
    "email": "paixaucameroun8@gmail.com",
    "phone_1": "+237 691 483 934",
    "phone_2": "+237 654 590 770",
    "meta_description": (
        "Paul TAFEM, professionnel de la communication, du marketing et de la "
        "publicité à Yaoundé : stratégie, campagnes, contenus et événementiel."
    ),
}

KEY_FACTS = [
    ("Formation", "Master II", "Publicité & Marketing"),
    ("Base académique", "Licence Pro.", "Communication des Organisations"),
    ("Terrain", "Communication", "Marketing · Digital"),
    ("Transmission", "Enseignant", "à YSEM"),
]

STRENGTHS = [
    ("Penser stratégiquement", "fa-solid fa-bullseye",
     "Comprendre les objectifs, les publics et les enjeux avant de définir "
     "les messages, les canaux et les actions."),
    ("Créer avec intention", "fa-solid fa-lightbulb",
     "Développer des contenus, des campagnes et des expériences de marque "
     "cohérents avec l'identité de chaque organisation."),
    ("Agir avec méthode", "fa-solid fa-magnifying-glass-chart",
     "Une culture de l'analyse, du contrôle et de la rigueur héritée de "
     "l'audit interne, au service de projets bien conduits."),
    ("Transmettre", "fa-solid fa-chalkboard-user",
     "Expliquer, former et faire monter les équipes en compétences, "
     "une pratique nourrie par l'enseignement."),
]

EXPERTISES = [
    ("Communication stratégique", "fa-solid fa-compass",
     "Positionnement, messages, communication institutionnelle, plan de "
     "communication et cohérence de marque.",
     "Positionnement\nPlan de communication\nCommunication institutionnelle\nCohérence de marque"),
    ("Publicité & campagnes", "fa-solid fa-bullhorn",
     "Conception de concepts publicitaires, copywriting, campagnes digitales, "
     "ciblage et optimisation des prises de parole.",
     "Concepts publicitaires\nCopywriting\nCampagnes digitales\nCiblage"),
    ("Marketing digital", "fa-solid fa-chart-line",
     "Social media, contenus, acquisition, parcours utilisateur, présence "
     "digitale et animation de communautés.",
     "Social media\nAcquisition\nParcours utilisateur\nCommunity management"),
    ("Événementiel", "fa-solid fa-calendar-check",
     "Conception d'événements, scénarisation, mobilisation, partenariats, "
     "coordination et communication avant, pendant et après.",
     "Scénarisation\nMobilisation\nPartenariats\nCoordination"),
    ("Création de contenus", "fa-solid fa-pen-nib",
     "Angles éditoriaux, rédaction, storytelling, messages publicitaires et "
     "contenus orientés conversion.",
     "Rédaction\nStorytelling\nLigne éditoriale\nContenus de conversion"),
    ("Web & outils digitaux", "fa-solid fa-laptop-code",
     "WordPress, WooCommerce, HTML/CSS, PHP/MySQL, SEO, Mailchimp et outils "
     "de gestion des campagnes.",
     "WordPress\nSEO\nE-mailing\nGestion de campagnes"),
]

SERVICES = [
    ("Stratégie de communication", "fa-solid fa-chess",
     "Diagnostic, positionnement, plateforme de communication, messages clés, "
     "plan de communication et recommandations stratégiques.",
     "Diagnostic\nPlateforme de communication\nMessages clés\nPlan de communication"),
    ("Communication institutionnelle", "fa-solid fa-building-columns",
     "Valorisation de l'identité, communication interne et externe, supports "
     "institutionnels et prise de parole.",
     "Communication interne\nCommunication externe\nSupports institutionnels"),
    ("Publicité & campagnes digitales", "fa-solid fa-bullhorn",
     "Conception de campagnes, concepts créatifs, copywriting, ciblage, "
     "diffusion sur les réseaux sociaux et optimisation des messages.",
     "Concepts créatifs\nCopywriting\nCampagnes sponsorisées\nSuivi des performances"),
    ("Marketing digital & social media", "fa-solid fa-hashtag",
     "Stratégie éditoriale, animation de communautés, contenus, acquisition "
     "et accompagnement des pages sociales.",
     "Stratégie éditoriale\nCalendrier de publication\nAnimation de communautés"),
    ("Branding & identité de marque", "fa-solid fa-fingerprint",
     "Territoire de marque, cohérence des prises de parole, storytelling, "
     "lignes éditoriales et valorisation de l'image.",
     "Territoire de marque\nStorytelling\nLigne éditoriale"),
    ("Création de contenus", "fa-solid fa-pen-nib",
     "Rédaction, accroches, scripts, storytelling, contenus publicitaires et "
     "supports de communication.",
     "Rédaction web\nScripts vidéo\nAccroches publicitaires"),
    ("Événementiel & activation", "fa-solid fa-calendar-days",
     "Conception, planification, coordination, mobilisation, communication "
     "événementielle, partenariats et expérience participant.",
     "Conception\nCoordination\nPartenariats\nExpérience participant"),
    ("Accompagnement digital & web", "fa-solid fa-laptop-code",
     "WordPress, WooCommerce, SEO, Mailchimp, HTML/CSS et outils digitaux pour "
     "structurer une présence web professionnelle.",
     "Site WordPress\nRéférencement (SEO)\nE-mailing"),
    ("Conseil & accompagnement", "fa-solid fa-handshake",
     "Audit de communication, recommandations, accompagnement de projets, "
     "formation et montée en compétences des équipes.",
     "Audit de communication\nRecommandations\nFormation des équipes"),
]

TOOLS = [
    ("WordPress", "fa-brands fa-wordpress"),
    ("WooCommerce", "fa-solid fa-cart-shopping"),
    ("HTML", "fa-brands fa-html5"),
    ("CSS", "fa-brands fa-css3-alt"),
    ("PHP", "fa-brands fa-php"),
    ("MySQL", "fa-solid fa-database"),
    ("SEO", "fa-solid fa-magnifying-glass"),
    ("Mailchimp", "fa-brands fa-mailchimp"),
]

EXPERIENCES = [
    {
        "title": "Responsable Communication & Marketing",
        "company": "YSEM",
        "domain": "Communication · Marketing",
        "icon_class": "fa-solid fa-bullhorn",
        "is_current": True,
        "description": (
            "Pilotage de la communication institutionnelle et commerciale, campagnes "
            "de recrutement, contenus digitaux, stratégie social media, valorisation "
            "des programmes, événements et partenariats."
        ),
        "skills": "Stratégie\nSocial media\nCampagnes\nÉvénementiel\nBranding",
    },
    {
        "title": "Enseignant",
        "company": "YSEM",
        "domain": "Enseignement",
        "icon_class": "fa-solid fa-chalkboard-user",
        "is_current": True,
        "description": (
            "Transmission de connaissances et accompagnement des étudiants autour "
            "de la communication, du marketing, de la publicité et des pratiques "
            "professionnelles."
        ),
        "skills": "Pédagogie\nCommunication\nMarketing\nAccompagnement",
    },
    {
        "title": "Auditeur interne",
        "company": "BANGE BANK Cameroun",
        "domain": "Audit · Banque",
        "icon_class": "fa-solid fa-scale-balanced",
        "description": (
            "Expérience dans un environnement bancaire exigeant, avec une approche "
            "structurée de l'analyse, des procédures, du contrôle et de la maîtrise "
            "des risques."
        ),
        "skills": "Analyse\nContrôle\nRigueur\nReporting",
    },
    {
        "title": "Fondateur",
        "company": "Light Service",
        "status": "Projet entrepreneurial",
        "domain": "Événementiel",
        "icon_class": "fa-solid fa-lightbulb",
        "description": (
            "Création et développement d'une agence événementielle : conception, "
            "organisation, coordination et communication événementielle."
        ),
        "skills": "Événementiel\nCoordination\nCréativité\nGestion de projet",
    },
]

JOURNEY = [
    ("formation", "Master II Publicité & Marketing", "",
     "Approfondissement des stratégies publicitaires, du marketing, de la "
     "communication et des pratiques professionnelles."),
    ("formation", "Licence professionnelle en Communication des Organisations", "",
     "Formation professionnelle en communication, stratégie, médias et organisation."),
    ("engagement", "Président d'association étudiante", "",
     "Deux années de mandat à la tête d'une association étudiante."),
    ("engagement", "Major de promotion", "",
     "Distinction obtenue lors de la soutenance d'un projet web."),
    ("engagement", "Organisation d'événements et de conférences", "",
     "Conception et coordination de rencontres, conférences et temps forts."),
    ("engagement", "Travaux en communication, marketing et publicité", "",
     "Recherches et productions académiques sur les pratiques de communication."),
]

CATEGORIES = [
    ("Stratégie", "strategie"),
    ("Événementiel", "evenementiel"),
    ("Recherche", "recherche"),
    ("Digital", "digital"),
]

PROJECTS = [
    {
        "title": "Communication & recrutement · YSEM",
        "category": "strategie",
        "tags": "Stratégie\nÉducation",
        "client": "YSEM",
        "short_description": (
            "Campagnes de recrutement et de valorisation des formations : contenus, "
            "affiches, messages, social media, événements et partenariats."
        ),
        "description": (
            "Conception et déploiement des campagnes de recrutement et de valorisation "
            "des formations de l'école : contenus, affiches, messages, social media, "
            "événements et partenariats."
        ),
        "objectives": "Transformer l'attention en prise de contact et en inscription.",
        "is_featured": True,
    },
    {
        "title": "YSEM Business Challenge",
        "category": "evenementiel",
        "tags": "Événement\nEntrepreneuriat",
        "client": "YSEM",
        "short_description": (
            "Conception et communication d'un rendez-vous autour de l'entrepreneuriat, "
            "de la culture, des talents étudiants et de la prise de parole."
        ),
        "description": (
            "Conception et communication d'un rendez-vous autour de l'entrepreneuriat, "
            "de la culture, des talents étudiants et de la prise de parole."
        ),
        "is_featured": True,
    },
    {
        "title": "MAPAN · Urgent2K PLC",
        "category": "recherche",
        "tags": "Recherche\nPublicité digitale",
        "client": "Urgent2K PLC",
        "short_description": (
            "Travail de recherche consacré à l'impact de la publicité digitale dans "
            "le processus de recrutement des utilisateurs de MAPAN."
        ),
        "description": (
            "Travail de recherche consacré à l'impact de la publicité digitale dans "
            "le processus de recrutement des utilisateurs de MAPAN."
        ),
        "is_featured": True,
    },
    {
        "title": "Projet intranet & présence digitale",
        "category": "digital",
        "tags": "Digital\nWeb",
        "short_description": (
            "Projet web utilisant WordPress, HTML/CSS et PHP/MySQL, orienté "
            "expérience et organisation de l'information."
        ),
        "description": (
            "Conception d'un projet web utilisant WordPress, HTML/CSS et PHP/MySQL, "
            "avec une approche orientée expérience et organisation de l'information."
        ),
    },
]

SOCIALS = [
    ("linkedin", "", "https://www.linkedin.com/in/paul-tafem-396797211", False),
    ("facebook", "", "https://www.facebook.com/share/1CCVPFoXed/?mibextid=wwXIfr", False),
    ("tiktok", "YSEM Yaoundé", "https://www.tiktok.com/@ysem_yaounde", True),
]


class Command(BaseCommand):
    help = "Charge le contenu initial du portfolio (cahier des charges)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--remplacer",
            action="store_true",
            help="Supprime le contenu existant des rubriques avant de le recharger "
                 "(le profil et les messages sont conservés).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        replace = options["remplacer"]

        self._load_profile()

        self._load(KeyFact, replace, [
            KeyFact(label=l, value=v, detail=d, order=i)
            for i, (l, v, d) in enumerate(KEY_FACTS, 1)
        ])
        self._load(Strength, replace, [
            Strength(title=t, icon=ic, description=d, order=i)
            for i, (t, ic, d) in enumerate(STRENGTHS, 1)
        ])
        self._load(Expertise, replace, [
            Expertise(title=t, icon=ic, description=d, skills=s, order=i)
            for i, (t, ic, d, s) in enumerate(EXPERTISES, 1)
        ])
        self._load(Service, replace, [
            Service(title=t, icon=ic, description=d, deliverables=s, order=i)
            for i, (t, ic, d, s) in enumerate(SERVICES, 1)
        ])
        self._load(Tool, replace, [
            Tool(name=n, icon=ic, order=i) for i, (n, ic) in enumerate(TOOLS, 1)
        ])
        self._load(SocialAccount, replace, [
            SocialAccount(platform=p, label=l, url=u, is_managed=m, order=i)
            for i, (p, l, u, m) in enumerate(SOCIALS, 1)
        ])
        self._load(ProfessionalExperience, replace, [
            ProfessionalExperience(order=i, **data)
            for i, data in enumerate(EXPERIENCES, 1)
        ])
        self._load(JourneyItem, replace, [
            JourneyItem(category=c, title=t, organization=o, description=d, order=i)
            for i, (c, t, o, d) in enumerate(JOURNEY, 1)
        ])
        self._load_projects(replace)

        self.stdout.write(self.style.SUCCESS("Contenu chargé."))

    def _load(self, model, replace, objects):
        name = model._meta.verbose_name_plural
        if replace:
            model.objects.all().delete()
        elif model.objects.exists():
            self.stdout.write(f"  · {name} : déjà renseigné, ignoré.")
            return
        model.objects.bulk_create(objects)
        self.stdout.write(f"  · {name} : {len(objects)} élément(s) ajouté(s).")

    def _load_profile(self):
        profile = Profile.objects.first()
        if profile is None:
            Profile.objects.create(**PROFILE)
            self.stdout.write("  · Profil : créé.")
            return

        filled = [field for field, value in PROFILE.items() if not getattr(profile, field)]
        for field in filled:
            setattr(profile, field, PROFILE[field])
        if filled:
            profile.save()
        self.stdout.write(f"  · Profil : {len(filled)} champ(s) vide(s) complété(s).")

    def _load_projects(self, replace):
        for order, (name, slug) in enumerate(CATEGORIES, 1):
            ProjectCategory.objects.get_or_create(
                slug=slug, defaults={"name": name, "order": order}
            )

        if replace:
            Project.objects.all().delete()
        elif Project.objects.exists():
            self.stdout.write("  · Projets : déjà renseigné, ignoré.")
            return

        for order, data in enumerate(PROJECTS, 1):
            data = dict(data)
            data["category"] = ProjectCategory.objects.get(slug=data["category"])
            Project.objects.create(order=order, **data)
        self.stdout.write(f"  · Projets : {len(PROJECTS)} élément(s) ajouté(s).")

