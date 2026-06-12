from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Genre, Movie


class RegisterForm(UserCreationForm):
    """Создает пользователя через HTML-форму регистрации."""

    email = forms.EmailField(required=False)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


class MovieForm(forms.ModelForm):
    """Проверяет и сохраняет данные формы создания или изменения фильма."""

    class Meta:
        model = Movie
        fields = ["title", "director", "rating", "description", "release_year", "genres"]
        widgets = {
            "rating": forms.NumberInput(attrs={"min": 1, "max": 10}),
            "release_year": forms.NumberInput(attrs={"min": 1888}),
            "description": forms.Textarea(attrs={"rows": 5}),
            "genres": forms.CheckboxSelectMultiple,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["release_year"].widget.attrs["max"] = date.today().year


class GenreForm(forms.ModelForm):
    """Проверяет и сохраняет название жанра."""

    class Meta:
        model = Genre
        fields = ["name"]
