from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.conf import settings

from .forms import BookForm, BorrowRequestForm
from .models import Book, BorrowRequest


def error_403(request, exception=None):
    return render(request, "403.html", status=403)


def home(request):
    context = {
        "latest_books": Book.objects.select_related("owner").all()[:6],
        "total_books": Book.objects.count(),
        "available_books": Book.objects.filter(status=Book.Status.AVAILABLE).count(),
    }
    return render(request, "home.html", context)


def book_list(request):
    qs = Book.objects.select_related("owner", "owner__profile")
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    category = request.GET.get("category", "")
    listing_type = request.GET.get("type", "")

    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(author__icontains=q) | Q(isbn__icontains=q.replace("-", "")))
    if status in Book.Status.values:
        qs = qs.filter(status=status)
    if category in Book.Category.values:
        qs = qs.filter(category=category)
    if listing_type in Book.ListingType.values:
        qs = qs.filter(listing_type=listing_type)

    paginator = Paginator(qs, settings.BOOKS_PER_PAGE)
    raw_page = request.GET.get("page", "1")
    page_obj = paginator.get_page(raw_page)  # safe: bad/out-of-range values fall back to a valid page

    try:
        requested = int(raw_page)
    except (TypeError, ValueError):
        requested = 1
    if requested != page_obj.number and "page" in request.GET:
        messages.info(request, f"Page '{raw_page}' does not exist - showing page {page_obj.number}.")

    params = request.GET.copy()
    params.pop("page", None)

    context = {
        "page_obj": page_obj,
        "page_range": list(paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1)),
        "ellipsis": paginator.ELLIPSIS,
        "qs": params.urlencode(),
        "q": q,
        "status": status,
        "category": category,
        "listing_type": listing_type,
        "status_choices": Book.Status.choices,
        "category_choices": Book.Category.choices,
        "type_choices": Book.ListingType.choices,
        "total": paginator.count,
    }
    return render(request, "books/book_list.html", context)


def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related("owner", "owner__profile"), pk=pk)
    is_owner = request.user.is_authenticated and book.owner_id == request.user.id
    form = None
    existing_request = None
    incoming = None
    if request.user.is_authenticated:
        if is_owner:
            incoming = book.requests.select_related("requester")
        else:
            existing_request = book.requests.filter(requester=request.user).first()
            form = BorrowRequestForm(book=book, requester=request.user)
    return render(
        request,
        "books/book_detail.html",
        {"book": book, "is_owner": is_owner, "form": form,
         "existing_request": existing_request, "incoming": incoming},
    )


@login_required
def book_create(request):
    form = BookForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        book = form.save(commit=False)
        book.owner = request.user
        book.save()
        messages.success(request, "Book listed successfully.")
        return redirect(book)
    return render(request, "books/book_form.html", {"form": form, "mode": "create"})


@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id:
        raise PermissionDenied("Only the owner can edit this listing.")
    form = BookForm(request.POST or None, instance=book)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Listing updated.")
        return redirect(book)
    return render(request, "books/book_form.html", {"form": form, "mode": "update", "book": book})


@login_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id:
        raise PermissionDenied("Only the owner can delete this listing.")
    if request.method == "POST":
        title = book.title
        book.delete()
        messages.success(request, f"'{title}' was deleted.")
        return redirect("books:dashboard")
    return render(request, "books/book_confirm_delete.html", {"book": book})


@login_required
@require_POST
def request_create(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = BorrowRequestForm(request.POST, book=book, requester=request.user)
    if form.is_valid():
        req = form.save(commit=False)
        req.book = book
        req.requester = request.user
        req.save()
        messages.success(request, "Request sent to the owner.")
        return redirect(book)
    is_owner = book.owner_id == request.user.id
    return render(
        request,
        "books/book_detail.html",
        {"book": book, "is_owner": is_owner, "form": form, "existing_request": None, "incoming": None},
        status=400,
    )


@login_required
@require_POST
def request_respond(request, pk, action):
    req = get_object_or_404(BorrowRequest.objects.select_related("book"), pk=pk)
    if req.book.owner_id != request.user.id:
        raise PermissionDenied("Only the book owner can respond to requests.")
    if action not in ("approve", "decline"):
        raise PermissionDenied("Unknown action.")
    if req.status != BorrowRequest.Status.PENDING:
        messages.warning(request, "This request has already been handled.")
        return redirect("books:dashboard")
    if action == "approve":
        if not req.book.is_available:
            messages.error(request, "The book is no longer available, so it cannot be approved.")
            return redirect("books:dashboard")
        req.status = BorrowRequest.Status.APPROVED
        req.book.status = Book.Status.RESERVED
        req.book.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Approved. '{req.book.title}' is now marked Reserved.")
    else:
        req.status = BorrowRequest.Status.DECLINED
        messages.info(request, "Request declined.")
    req.save(update_fields=["status"])
    return redirect("books:dashboard")


@login_required
def dashboard(request):
    my_books = Book.objects.filter(owner=request.user)
    incoming = BorrowRequest.objects.filter(book__owner=request.user).select_related("book", "requester")
    outgoing = BorrowRequest.objects.filter(requester=request.user).select_related("book", "book__owner")
    return render(
        request,
        "books/dashboard.html",
        {"my_books": my_books, "incoming": incoming, "outgoing": outgoing},
    )
