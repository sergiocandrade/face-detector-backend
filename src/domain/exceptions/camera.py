from domain.exceptions.domain import DomainException, NotFoundException


class CameraNotFoundException(NotFoundException):
    def __init__(self) -> None:
        super().__init__("Camera")

class CameraNotAssociatedwithNode(DomainException):
    def __init__(self) -> None:
        super().__init__("Camera is not associated with the node")
