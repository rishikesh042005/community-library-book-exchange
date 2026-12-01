from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import Book, BorrowRequest
from .validators import clean_isbn


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = (
            "title", "author", "isbn", "edition", "copies",
            "category", "condition", "listing_type", "status", "description",
        )
        widgets = {
            "title": forms.TextInput(attrs={"required": True, "maxlength": 200, "placeholder": "e.g. Introduction to Algorithms"}),
            "author": forms.TextInput(attrs={"required": True, "maxlength": 150, "placeholder": "e.g. Thomas H. Cormen"}),
            "isbn": forms.TextInput(attrs={"required": True, "maxlength": 17, "placeholder": "978-0-262-03384-8", "data-isbn": "1"}),
            "edition": forms.NumberInput(attrs={"min": 1, "max": 50}),
            "copies": forms.NumberInput(attrs={"min": 1, "max": 20}),
            "description": forms.Textarea(attrs={"rows": 4, "maxlength": 1000}),
        }
        help_texts = {
            "isbn": "ISBN-10 or ISBN-13; hyphens allowed.",
            "edition": "Between 1 and 50.",
            "copies": "Between 1 and 20.",
        }

    def clean_title(self):
        value = self.cleaned_data["title"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Title must have at least 2 characters.")
        return value

    def clean_author(self):
        value = self.cleaned_data["author"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Author must have at least 2 characters.")
        return value

    def clean_isbn(self):
        return clean_isbn(self.cleaned_data["isbn"])  # stored without hyphens


class BorrowRequestForm(forms.ModelForm):
    class Meta:
        model = BorrowRequest
        fields = ("message", "return_by")
        widgets = {
            "message": forms.Textarea(attrs={"rows": 3, "required": True, "minlength": 10, "maxlength": 500,
                                             "placeholder": "Tell the owner why you need it and when you can pick it up."}),
            "return_by": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, book=None, requester=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.book = book
        self.requester = requester

    def clean_message(self):
        value = self.cleaned_data["message"].strip()
        if len(value) < 10:
            raise forms.ValidationError("Please write at least 10 characters.")
        return value

    def clean_return_by(self):
        value = self.cleaned_data.get("return_by")
        if value:
            today = timezone.localdate()
            if value <= today:
                raise forms.ValidationError("Date must be in the future.")
            if value > today + timedelta(days=180):
                raise forms.ValidationError("Date cannot be more than 180 days away.")
        return value

    def clean(self):
        cleaned = super().clean()
        if self.book is not None and self.requester is not None:
            if self.book.owner_id == self.requester.id:
                raise forms.ValidationError("You cannot request your own book.")
            if not self.book.is_available:
                raise forms.ValidationError("This book is not available right now.")
            if BorrowRequest.objects.filter(
                book=self.book, requester=self.requester, status=BorrowRequest.Status.PENDING
            ).exists():
                raise forms.ValidationError("You already have a pending request for this book.")
        return cleaned
