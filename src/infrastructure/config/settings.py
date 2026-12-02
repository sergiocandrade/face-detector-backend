from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Read from environment variables (names are case-insensitive)."""

    AWS_REGION: str = "us-east-2"
    FACE_DETECTOR_TABLE: str = "face-detector"
    # Set to e.g. http://localhost:8000 to use DynamoDB Local.
    DYNAMODB_ENDPOINT_URL: Optional[str] = None
