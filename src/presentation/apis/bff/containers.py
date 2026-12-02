import boto3
from dependency_injector import containers, providers

from application.use_cases.edge.receive_detection import ReceiveDetectionUseCase
from domain.services.camera import CameraService
from domain.services.detection import DetectionService
from domain.services.node_authentication import NodeAuthenticationService
from infrastructure.config.settings import Settings
from infrastructure.dynamodb import table as tables
from infrastructure.s3 import S3ImageStorage
from infrastructure.dynamodb.repositories import (
    DynamoDBCameraRepository,
    DynamoDBDetectionRepository,
    DynamoDBNodeRepository,
    DynamoDBNodeTokenRepository,
    DynamoDBOrganizationRepository,
    DynamoDBSiteRepository,
    DynamoDBZoneRepository,
)


def _table(name: str, settings: providers.Provider, resource: providers.Provider) -> providers.Singleton:
    return providers.Singleton(
        tables.get_table,
        name,
        prefix=settings.provided.DYNAMODB_TABLE_PREFIX,
        dynamodb_resource=resource,
    )


class Container(containers.DeclarativeContainer):
    
    settings = providers.Singleton(Settings)

    dynamodb_resource = providers.Singleton(
        boto3.resource,
        "dynamodb",
        region_name=settings.provided.AWS_REGION,
        endpoint_url=settings.provided.DYNAMODB_ENDPOINT_URL,
    )

    s3_client = providers.Singleton(
        boto3.client,
        "s3",
        region_name=settings.provided.AWS_REGION,
        endpoint_url=settings.provided.S3_ENDPOINT_URL,
    )

    image_storage = providers.Singleton(
        S3ImageStorage,
        s3_client=s3_client,
        bucket=settings.provided.S3_DETECTION_BUCKET_NAME,
    )

    # One table per domain model.
    organization_table = _table(tables.ORGANIZATIONS, settings, dynamodb_resource)
    site_table = _table(tables.SITES, settings, dynamodb_resource)
    zone_table = _table(tables.ZONES, settings, dynamodb_resource)
    node_table = _table(tables.NODES, settings, dynamodb_resource)
    camera_table = _table(tables.CAMERAS, settings, dynamodb_resource)
    detection_table = _table(tables.DETECTIONS, settings, dynamodb_resource)
    node_token_table = _table(tables.NODE_TOKENS, settings, dynamodb_resource)

    organization_repository = providers.Factory(DynamoDBOrganizationRepository, table=organization_table)
    site_repository = providers.Factory(DynamoDBSiteRepository, table=site_table)
    zone_repository = providers.Factory(DynamoDBZoneRepository, table=zone_table)
    node_repository = providers.Factory(DynamoDBNodeRepository, table=node_table)
    camera_repository = providers.Factory(DynamoDBCameraRepository, table=camera_table)
    detection_repository = providers.Factory(DynamoDBDetectionRepository, table=detection_table)
    node_token_repository = providers.Factory(DynamoDBNodeTokenRepository, table=node_token_table)

    camera_service = providers.Factory(
        CameraService,
        cameras=camera_repository,
    )

    node_authentication_service = providers.Factory(
        NodeAuthenticationService,
        tokens=node_token_repository,
        nodes=node_repository,
    )

    detection_service = providers.Factory(
        DetectionService,
        detections=detection_repository,
    )

    receive_detection_use_case = providers.Factory(
        ReceiveDetectionUseCase,
        camera_service=camera_service,
        detection_service=detection_service,
        image_storage=image_storage,
    )
