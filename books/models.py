from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse

from .validators import validate_isbn, validate_not_blank


class Book(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        BORROWED = "borrowed", "Borrowed"

    class ListingType(models.TextChoices):
        LEND = "lend", "Lend"
        SWAP = "swap", "Swap"

    class Category(models.TextChoices):
        TEXTBOOK = "textbook", "Textbook"
        REFERENCE = "reference", "Reference manual"
        EXAM = "exam_guide", "Exam guide"
        OTHER = "other", "Other"

    class Condition(models.TextChoices):
        NEW = "new", "Like new"
        GOOD = "good", "Good"
        FAIR = "fair", "Fair"
        WORN = "worn", "Worn"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=200, validators=[validate_not_blank])
    author = models.CharField(max_length=150, validators=[validate_not_blank])
    isbn = models.CharField("ISBN", max_length=17, validators=[validate_isbn])
    edition = models.PositiveSmallIntegerField(
        default=1, validators=[MinValueValidator(1), MaxValueValidator(50)]
    )
    copies = models.PositiveSmallIntegerField(
        "Number of copies", default=1, validators=[MinValueValidator(1), MaxValueValidator(20)]
    )
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.TEXTBOOK)
    condition = models.CharField(max_length=10, choices=Condition.choices, default=Condition.GOOD)
    listing_type = models.CharField(max_length=10, choices=ListingType.choices, default=ListingType.LEND)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.AVAILABLE)
    description = models.TextField(blank=True, max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.title} ({self.author})"

    def get_absolute_url(self):
        return reverse("books:detail", args=[self.pk])

    @property
    def is_available(self):
        return self.status == self.Status.AVAILABLE


class BorrowRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="requests")
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="borrow_requests"
    )
    message = models.TextField(max_length=500)
    return_by = models.DateField("Needed until", null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.requester} -> {self.book.title} [{self.status}]"
