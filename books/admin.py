from django.contrib import admin

from .models import Book, BorrowRequest


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "isbn", "owner", "status", "listing_type", "created_at")
    list_filter = ("status", "category", "listing_type")
    search_fields = ("title", "author", "isbn")


@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ("book", "requester", "status", "created_at")
    list_filter = ("status",)
