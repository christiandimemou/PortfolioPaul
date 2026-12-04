
from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # Champ piège pour limiter certains envois automatisés.
    website = forms.CharField(
        required=False,
        label="",
        widget=forms.TextInput(
            attrs={
                "tabindex": "-1",
                "autocomplete": "off",
                "class": "contact-honeypot",
            }
        ),
    )

    class Meta:
        model = ContactMessage
        fields = [
            "name",
            "email",
            "phone",
            "subject",
            "message",
        ]

        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": "Votre nom complet",
                    "autocomplete": "name",
                    "maxlength": "150",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "vous@exemple.com",
                    "autocomplete": "email",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "placeholder": "+237 ...",
                    "autocomplete": "tel",
                }
            ),
            "subject": forms.Select(),
            "message": forms.Textarea(
                attrs={
                    "placeholder": "Présentez votre demande...",
                    "rows": 6,
                    "maxlength": "5000",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["subject"].choices = [("", "Sélectionnez un objet")] + list(
            ContactMessage.SUBJECT_CHOICES
        )

    def clean_website(self):
        website = self.cleaned_data.get("website", "")
        if website:
            raise forms.ValidationError(
                "Impossible de valider cette soumission."
            )
        return website
