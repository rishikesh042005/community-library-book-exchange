from .models import BorrowRequest


def nav_counts(request):
    """Adds the number of pending requests on the user's books to every template."""
    if request.user.is_authenticated:
        count = BorrowRequest.objects.filter(
            book__owner=request.user, status=BorrowRequest.Status.PENDING
        ).count()
        return {"pending_requests_count": count}
    return {}
