from __future__ import annotations


class S3ImageStorage:
    """Stores detection images in one S3 bucket."""

    def __init__(self, s3_client, bucket: str):
        self.s3 = s3_client
        self.bucket = bucket

    def save(self, key: str, content: bytes, content_type: str) -> None:
        self.s3.put_object(Bucket=self.bucket, Key=key, Body=content, ContentType=content_type)
