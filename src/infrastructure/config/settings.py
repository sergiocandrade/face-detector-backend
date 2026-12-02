from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Read from environment variables (names are case-insensitive)."""

    AWS_REGION: str = "us-east-2"
    # Tables are named "<prefix>-<table>", e.g. "face-detector-cameras".
    DYNAMODB_TABLE_PREFIX: str = "face-detector"
    # Set to e.g. http://localhost:8000 to use DynamoDB Local.
    DYNAMODB_ENDPOINT_URL: Optional[str] = None
    # Bucket for detection images (required, no default).
    S3_DETECTION_BUCKET_NAME: str
    # Set to e.g. http://localhost:4566 to use LocalStack.
    S3_ENDPOINT_URL: Optional[str] = None
