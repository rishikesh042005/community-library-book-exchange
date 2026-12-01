import os

from django.conf import settings
from django.core.exceptions import ValidationError


def validate_avatar_extension(file):
    ext = os.path.splitext(file.name)[1].lower().lstrip(".")
    allowed = settings.AVATAR_ALLOWED_EXTENSIONS
    if ext not in allowed:
        raise ValidationError(
            "Unsupported file type '.%(ext)s'. Allowed types: %(allowed)s.",
            params={"ext": ext or "?", "allowed": ", ".join(allowed)},
            code="invalid_extension",
        )


def validate_avatar_size(file):
    limit = settings.AVATAR_MAX_BYTES
    try:
        size = file.size
    except (OSError, ValueError):  # stored file missing on disk – nothing to validate
        return
    if size > limit:
        raise ValidationError(
            "Image is too large (%(size).1f MB). Maximum allowed size is %(max).0f MB.",
            params={"size": size / (1024 * 1024), "max": limit / (1024 * 1024)},
            code="file_too_large",
        )
