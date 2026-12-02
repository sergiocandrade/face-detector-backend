"""
Repository interfaces (ports). Services depend on these, not on DynamoDB.
Implementations live in infrastructure/dynamodb/repositories/.
"""

from domain.repositories.camera import CameraRepository
from domain.repositories.detection import DetectionRepository
from domain.repositories.image_storage import ImageStorage
from domain.repositories.node import NodeRepository
from domain.repositories.node_token import NodeTokenRepository
from domain.repositories.organization import OrganizationRepository
from domain.repositories.site import SiteRepository
from domain.repositories.zone import ZoneRepository

__all__ = [
    "CameraRepository",
    "DetectionRepository",
    "ImageStorage",
    "NodeRepository",
    "NodeTokenRepository",
    "OrganizationRepository",
    "SiteRepository",
    "ZoneRepository",
]
