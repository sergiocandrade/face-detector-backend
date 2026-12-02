from application.use_cases.edge.receive_detection import ReceiveDetectionUseCase
from fastapi import APIRouter, Depends, HTTPException, Response
from presentation.apis.bff.containers import Container
from presentation.apis.bff.dtos.edge.detection import DetectionRequest
from dependency_injector.wiring import Provider, inject
from collections.abc import Callable


router = APIRouter(prefix="/edge/detection", tags=["edge", "detection"])


@inject
def get_receive_detection_use_case(
    use_case_provider: Callable[[], ReceiveDetectionUseCase] = Depends(Provider[Container.receive_detection_use_case]),
) -> ReceiveDetectionUseCase:
    return use_case_provider()


@router.post("/", response_model=DetectionRequest, status_code=201)
def post_detection(
    request: DetectionRequest,
    use_case: ReceiveDetectionUseCase = Depends(get_receive_detection_use_case),
) -> DetectionRequest:
    entry = use_case.execute(
        
        phone=request.phone,
        region=request.region,
        insurance_categories=request.insurance_categories,
    )

    return DetectionRequest(id=entry.id, created_at=entry.created_at)