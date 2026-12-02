import boto3
from dependency_injector import containers, providers

from application.use_cases.edge.receive_detection import ReceiveDetectionUseCase
from domain.services.camera import CameraService
from domain.services.detection import DetectionService
from infrastructure.dynamodb.repositories import (
    DynamoDBCameraRepository,
    DynamoDBDetectionRepository,
    DynamoDBNodeRepository,
    DynamoDBZoneRepository,
)
from infrastructure.config.settings import Settings
from infrastructure.dynamodb.table import get_table


class Container(containers.DeclarativeContainer):
    settings = providers.Singleton(Settings)

    dynamodb_resource = providers.Singleton(
        boto3.resource,
        "dynamodb",
        region_name=settings.provided.AWS_REGION,
        endpoint_url=settings.provided.DYNAMODB_ENDPOINT_URL,
    )

    table = providers.Singleton(
        get_table,
        table_name=settings.provided.FACE_DETECTOR_TABLE,
        dynamodb_resource=dynamodb_resource,
    )

    camera_repository = providers.Factory(DynamoDBCameraRepository, table=table)
    zone_repository = providers.Factory(DynamoDBZoneRepository, table=table)
    node_repository = providers.Factory(DynamoDBNodeRepository, table=table)
    detection_repository = providers.Factory(DynamoDBDetectionRepository, table=table)

    camera_service = providers.Factory(
        CameraService,
        cameras=camera_repository,
        zones=zone_repository,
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
    )
