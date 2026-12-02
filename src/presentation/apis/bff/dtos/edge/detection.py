from datetime import datetime

from pydantic import Base64Bytes, BaseModel, Field


class DetectionRequest(BaseModel):
    camera_id: str
    confidence: float
    detected_at: datetime  # from the file name (camera clock)
    # Base64 of the image file (JPEG, PNG or WebP); decoded on arrival, 422 if not valid base64.
    image: Base64Bytes = Field(description="Base64-encoded image file")


class DetectionResponse(BaseModel):
    id: str
    created_at: datetime
