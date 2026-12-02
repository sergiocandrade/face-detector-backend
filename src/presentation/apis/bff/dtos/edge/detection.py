from datetime import datetime

from pydantic import BaseModel


class DetectionRequest(BaseModel):
    node_id: str
    camera_id: str
    confidence: float
    generated_at: datetime  # from the file name (camera clock)


class DetectionResponse(BaseModel):
    id: str
    created_at: datetime
