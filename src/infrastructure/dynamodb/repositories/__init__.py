"""DynamoDB implementations of the repository interfaces (single-table design)."""

from infrastructure.dynamodb.repositories.camera import DynamoDBCameraRepository
from infrastructure.dynamodb.repositories.detection import DynamoDBDetectionRepository
from infrastructure.dynamodb.repositories.node import DynamoDBNodeRepository
from infrastructure.dynamodb.repositories.organization import DynamoDBOrganizationRepository
from infrastructure.dynamodb.repositories.site import DynamoDBSiteRepository
from infrastructure.dynamodb.repositories.zone import DynamoDBZoneRepository

__all__ = [
    "DynamoDBCameraRepository",
    "DynamoDBDetectionRepository",
    "DynamoDBNodeRepository",
    "DynamoDBOrganizationRepository",
    "DynamoDBSiteRepository",
    "DynamoDBZoneRepository",
]
