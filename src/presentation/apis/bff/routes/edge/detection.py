from collections.abc import Callable

from dependency_injector.wiring import Provider, inject
from fastapi import APIRouter, Depends

from application.use_cases.edge.receive_detection import ReceiveDetectionUseCase
from domain.models import Node
from presentation.apis.bff.containers import Container
from presentation.apis.bff.dependencies.edge_auth import get_authenticated_node
from presentation.apis.bff.dtos.edge.detection import DetectionRequest, DetectionResponse


router = APIRouter(prefix="/edge/detection", tags=["edge", "detection"])


@inject
def get_receive_detection_use_case(
    use_case_provider: Callable[[], ReceiveDetectionUseCase] = Depends(Provider[Container.receive_detection_use_case]),
) -> ReceiveDetectionUseCase:
    return use_case_provider()


@router.post("/", response_model=DetectionResponse, status_code=201)
def post_detection(
    request: DetectionRequest,
    node: Node = Depends(get_authenticated_node),
    use_case: ReceiveDetectionUseCase = Depends(get_receive_detection_use_case),
) -> DetectionResponse:
    detection = use_case.execute(
        node_id=node.node_id,
        camera_id=request.camera_id,
        confidence=request.confidence,
        detected_at=request.detected_at,
        image=request.image,
    )
    return DetectionResponse(id=detection.detection_id, created_at=detection.received_at)
