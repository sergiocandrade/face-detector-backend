from __future__ import annotations

from domain.exceptions.detection import InvalidDetectionImageException

# (file signature, content type, extension)
_IMAGE_TYPES = (
    (b"\xff\xd8\xff", "image/jpeg", "jpg"),
    (b"\x89PNG\r\n\x1a\n", "image/png", "png"),
)


def detect_image_type(content: bytes) -> tuple[str, str]:
    """Return (content type, extension) from the file's first bytes, not from what the client says."""
    if not content:
        raise InvalidDetectionImageException("Image is empty")
    for signature, content_type, extension in _IMAGE_TYPES:
        if content.startswith(signature):
            return content_type, extension
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "image/webp", "webp"
    raise InvalidDetectionImageException()
