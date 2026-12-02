from __future__ import annotations

from typing import Protocol


class ImageStorage(Protocol):
    """Where detection images are kept (e.g. an S3 bucket)."""

    bucket: str

    def save(self, key: str, content: bytes, content_type: str) -> None: ...
