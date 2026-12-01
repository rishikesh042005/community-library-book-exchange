from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Profile
from .validators import validate_avatar_extension, validate_avatar_size

User = get_user_model()


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=60, required=True, label="Full name")
    email = forms.EmailField(required=True)
    avatar = forms.ImageField(
        required=False,
        validators=[validate_avatar_extension, validate_avatar_size],
        help_text="Optional. JPG, PNG, GIF or WEBP, max 2 MB.",
        widget=forms.ClearableFileInput(attrs={"accept": "image/*", "data-avatar-input": "1"}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "email")

    def clean_first_name(self):
        name = self.cleaned_data["first_name"].strip()
        if not name:
            raise forms.ValidationError("Please enter your name.")
        return name

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=commit)
        avatar = self.cleaned_data.get("avatar")
        if commit and avatar:
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.avatar = avatar
            profile.save()
        return user


class UserUpdateForm(forms.ModelForm):
    first_name = forms.CharField(max_length=60, required=True, label="Full name")
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("first_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This email is used by another account.")
        return email


class ProfileUpdateForm(forms.ModelForm):
    avatar = forms.ImageField(
        required=False,
        validators=[validate_avatar_extension, validate_avatar_size],
        help_text="JPG, PNG, GIF or WEBP, max 2 MB.",
        widget=forms.FileInput(attrs={"accept": "image/*", "data-avatar-input": "1"}),
    )
    remove_avatar = forms.BooleanField(required=False, label="Remove current photo")

    class Meta:
        model = Profile
        fields = ("avatar", "bio", "department", "room_number")
        widgets = {"bio": forms.Textarea(attrs={"rows": 3, "maxlength": 300})}

    def save(self, commit=True):
        profile = super().save(commit=False)
        old = Profile.objects.get(pk=profile.pk).avatar if profile.pk else None
        new_file = self.cleaned_data.get("avatar")
        if self.cleaned_data.get("remove_avatar") and not new_file:
            profile.avatar = None
        elif not new_file:
            profile.avatar = old  # keep the existing photo
        if commit:
            profile.save()
            if old and old.name and (new_file or self.cleaned_data.get("remove_avatar")):
                if old.name != (profile.avatar.name if profile.avatar else None):
                    old.storage.delete(old.name)
        return profile
