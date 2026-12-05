
from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["title", "text"]

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "review-input",
                "placeholder": "Заголовок відгуку"
            }),
            "text": forms.Textarea(attrs={
                "class": "review-textarea",
                "placeholder": "Розкажи про свій досвід користування LinkUp...",
                "rows": 5
            }),
        }

        labels = {
            "title": "Заголовок",
            "text": "Твій відгук",
        }
