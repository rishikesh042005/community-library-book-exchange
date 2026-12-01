"""Idempotent demo-data loader: admin + sample users + ~26 books + sample requests."""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from books.models import Book, BorrowRequest
from books.validators import isbn13_check_digit

User = get_user_model()

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@12345")
DEMO_PASSWORD = "Demo@12345"

USERS = [
    ("alice", "Alice Menon", "alice@example.com", "Computer Science", "Block A-204"),
    ("bob", "Bob Iyer", "bob@example.com", "Data Science", "Block B-110"),
    ("chitra", "Chitra Rao", "chitra@example.com", "Physics", "Block A-312"),
    ("dev", "Dev Sharma", "dev@example.com", "Mathematics", "Block C-021"),
]

# (title, author, category, listing_type, condition, status, edition, copies)
BOOKS = [
    ("Introduction to Algorithms", "Thomas H. Cormen", "textbook", "lend", "good", "available", 3, 2),
    ("Operating System Concepts", "Abraham Silberschatz", "textbook", "lend", "good", "available", 10, 1),
    ("Computer Networks", "Andrew S. Tanenbaum", "textbook", "swap", "fair", "available", 5, 1),
    ("Database System Concepts", "Abraham Silberschatz", "textbook", "lend", "new", "reserved", 7, 1),
    ("Artificial Intelligence: A Modern Approach", "Stuart Russell", "textbook", "lend", "good", "available", 4, 1),
    ("Pattern Recognition and Machine Learning", "Christopher Bishop", "reference", "lend", "good", "borrowed", 1, 1),
    ("The C Programming Language", "Brian W. Kernighan", "reference", "swap", "worn", "available", 2, 1),
    ("Python Cookbook", "David Beazley", "reference", "lend", "good", "available", 3, 1),
    ("Linear Algebra Done Right", "Sheldon Axler", "textbook", "lend", "good", "available", 3, 1),
    ("Probability and Statistics for Engineers", "Sheldon Ross", "textbook", "lend", "fair", "available", 6, 2),
    ("Discrete Mathematics and Its Applications", "Kenneth Rosen", "textbook", "swap", "good", "available", 8, 1),
    ("Compilers: Principles, Techniques and Tools", "Alfred Aho", "textbook", "lend", "good", "reserved", 2, 1),
    ("Clean Code", "Robert C. Martin", "reference", "lend", "new", "available", 1, 1),
    ("Design Patterns", "Erich Gamma", "reference", "lend", "fair", "available", 1, 1),
    ("GATE Computer Science Guide", "Made Easy Publications", "exam_guide", "lend", "good", "available", 4, 3),
    ("UGC NET Computer Science Paper II", "Arihant Experts", "exam_guide", "swap", "good", "available", 2, 2),
    ("GRE Quantitative Reasoning Practice", "ETS Staff", "exam_guide", "lend", "fair", "available", 3, 1),
    ("Quantum Mechanics: Concepts and Applications", "Nouredine Zettili", "textbook", "lend", "good", "available", 2, 1),
    ("Classical Mechanics", "John R. Taylor", "textbook", "lend", "good", "borrowed", 1, 1),
    ("Fundamentals of Physics", "David Halliday", "textbook", "swap", "fair", "available", 10, 1),
    ("Numerical Methods for Engineers", "Steven Chapra", "textbook", "lend", "good", "available", 7, 1),
    ("Deep Learning", "Ian Goodfellow", "reference", "lend", "new", "available", 1, 1),
    ("Speech and Language Processing", "Dan Jurafsky", "reference", "lend", "good", "available", 3, 1),
    ("Research Methodology: Methods and Techniques", "C. R. Kothari", "textbook", "lend", "good", "available", 4, 2),
    ("Thesis Writing Handbook", "Kate Turabian", "other", "swap", "good", "available", 9, 1),
    ("Cracking the Coding Interview", "Gayle McDowell", "exam_guide", "lend", "good", "available", 6, 1),
]


class Command(BaseCommand):
    help = "Load demo users and books (does nothing if books already exist)."

    def handle(self, *args, **options):
        if not User.objects.filter(username=ADMIN_USERNAME).exists():
            User.objects.create_superuser(ADMIN_USERNAME, "admin@example.com", ADMIN_PASSWORD)
            self.stdout.write(f"Created superuser '{ADMIN_USERNAME}'.")

        if Book.objects.exists():
            self.stdout.write("Books already present - skipping demo data.")
            return

        users = []
        for username, name, email, dept, room in USERS:
            user, created = User.objects.get_or_create(username=username, defaults={"first_name": name, "email": email})
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            profile = user.profile
            profile.department, profile.room_number = dept, room
            profile.bio = f"Postgraduate student in {dept}."
            profile.save()
            users.append(user)

        for i, (title, author, cat, ltype, cond, status, edition, copies) in enumerate(BOOKS):
            first12 = f"978{(100000000 + i * 7919) % 1000000000:09d}"
            Book.objects.create(
                owner=users[i % len(users)],
                title=title,
                author=author,
                isbn=first12 + isbn13_check_digit(first12),
                edition=edition,
                copies=copies,
                category=cat,
                condition=cond,
                listing_type=ltype,
                status=status,
                description=f"{title} by {author}. Happy to share with fellow residents - please request politely!",
            )

        available = Book.objects.filter(status=Book.Status.AVAILABLE).exclude(owner=users[1]).first()
        if available:
            BorrowRequest.objects.create(
                book=available, requester=users[1],
                message="Hi! I need this for my semester project. Can I borrow it for two weeks?",
            )
        self.stdout.write(self.style.SUCCESS(
            f"Loaded {len(USERS)} demo users and {len(BOOKS)} books. Demo password: {DEMO_PASSWORD}"
        ))
