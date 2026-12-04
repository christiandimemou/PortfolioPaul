"""Transforme la catégorie des projets (liste figée dans le code) en table
administrable, en conservant la catégorie des projets existants."""

import django.db.models.deletion
from django.db import migrations, models
from django.utils.text import slugify


OLD_LABELS = {
    "communication": "Communication",
    "marketing": "Marketing",
    "digital": "Digital",
    "evenementiel": "Événementiel",
}


def copy_categories(apps, schema_editor):
    Project = apps.get_model("portfolio", "Project")
    ProjectCategory = apps.get_model("portfolio", "ProjectCategory")

    for project in Project.objects.all():
        if not project.category:
            continue
        label = OLD_LABELS.get(project.category, project.category.capitalize())
        category, _ = ProjectCategory.objects.get_or_create(
            slug=slugify(project.category),
            defaults={"name": label},
        )
        project.category_ref = category
        project.save(update_fields=["category_ref"])


def restore_categories(apps, schema_editor):
    Project = apps.get_model("portfolio", "Project")
    for project in Project.objects.select_related("category_ref"):
        project.category = project.category_ref.slug if project.category_ref else "communication"
        project.save(update_fields=["category"])


class Migration(migrations.Migration):

    dependencies = [
        ("portfolio", "0005_professionalexperience"),
    ]

    operations = [
        migrations.CreateModel(
            name="ProjectCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=80, verbose_name="Nom")),
                ("slug", models.SlugField(max_length=90, unique=True, verbose_name="Identifiant URL")),
                ("order", models.PositiveIntegerField(default=0, verbose_name="Ordre d'affichage")),
            ],
            options={
                "verbose_name": "Catégorie de projet",
                "verbose_name_plural": "Catégories de projets",
                "ordering": ["order", "name"],
            },
        ),
        migrations.AddField(
            model_name="project",
            name="category_ref",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="projects",
                to="portfolio.projectcategory",
                verbose_name="Catégorie",
            ),
        ),
        migrations.RunPython(copy_categories, restore_categories),
        migrations.RemoveField(model_name="project", name="category"),
        migrations.RenameField(model_name="project", old_name="category_ref", new_name="category"),
    ]
