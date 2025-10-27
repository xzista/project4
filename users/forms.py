from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

User = get_user_model()


class UserRegisterForm(UserCreationForm):
    """
    Форма регистрации нового пользователя.
    """

    password1 = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(
            attrs={"placeholder": "Введите пароль", "class": "form-control"}
        ),
    )
    password2 = forms.CharField(
        label="Подтверждение пароля",
        widget=forms.PasswordInput(
            attrs={"placeholder": "Повторите пароль", "class": "form-control"}
        ),
    )

    class Meta:
        model = User
        fields = ("email", "first_name", "last_name")
        widgets = {
            "email": forms.EmailInput(
                attrs={"placeholder": "Введите email", "class": "form-control"}
            ),
            "first_name": forms.TextInput(
                attrs={"placeholder": "Имя", "class": "form-control"}
            ),
            "last_name": forms.TextInput(
                attrs={"placeholder": "Фамилия", "class": "form-control"}
            ),
        }


class UserUpdateForm(UserChangeForm):
    """
    Форма для редактирования профиля пользователя.
    """

    password = None  # скрываем поле пароля

    class Meta:
        model = User
        fields = ("email", "first_name", "last_name")
        widgets = {
            "email": forms.EmailInput(
                attrs={"readonly": "readonly", "class": "form-control"}
            ),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
        }
