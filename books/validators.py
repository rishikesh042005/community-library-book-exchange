import re

from django.core.exceptions import ValidationError


def clean_isbn(value):
    """Strip spaces/hyphens and upper-case a trailing X."""
    return re.sub(r"[\s-]", "", value or "").upper()


def isbn13_check_digit(first12):
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(first12))
    return str((10 - total % 10) % 10)


def validate_isbn(value):
    """Accept a valid ISBN-10 or ISBN-13 (hyphens/spaces allowed) including checksum."""
    isbn = clean_isbn(value)
    if len(isbn) == 13:
        if not isbn.isdigit() or isbn13_check_digit(isbn[:12]) != isbn[12]:
            raise ValidationError("Invalid ISBN-13 (check digit does not match).", code="invalid_isbn")
    elif len(isbn) == 10:
        if not re.fullmatch(r"\d{9}[\dX]", isbn):
            raise ValidationError("Invalid ISBN-10 format.", code="invalid_isbn")
        total = sum((10 - i) * (10 if c == "X" else int(c)) for i, c in enumerate(isbn))
        if total % 11 != 0:
            raise ValidationError("Invalid ISBN-10 (check digit does not match).", code="invalid_isbn")
    else:
        raise ValidationError("ISBN must have 10 or 13 digits.", code="invalid_isbn")


def validate_not_blank(value):
    if not value or not str(value).strip():
        raise ValidationError("This field cannot be blank or only spaces.", code="blank")
