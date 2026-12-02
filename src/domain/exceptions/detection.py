from domain.exceptions.domain import DomainException


class InvalidDetectionImageException(DomainException):
    def __init__(self, message: str = "Image must be a JPEG, PNG or WebP file") -> None:
        super().__init__(message)
