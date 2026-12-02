from __future__ import annotations

from datetime import datetime
from typing import Optional

from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from domain.models import DetectionModel
from infrastructure.dynamodb import keys, mappers
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import BY_SITE, BY_ZONE


class DynamoDBDetectionRepository(BaseRepository[DetectionModel]):
    model = DetectionModel

    def save(self, detection: DetectionModel) -> bool:
        """Insert once. S3 can deliver the same event twice, so duplicates are skipped."""
        item = mappers.to_item(
            detection, detection_sk=keys.detection_sk(detection.generated_at, detection.detection_id)
        )
        try:
            self.table.put_item(Item=item, ConditionExpression="attribute_not_exists(camera_id)")
            return True
        except ClientError as err:
            if err.response["Error"]["Code"] == "ConditionalCheckFailedException":
                return False
            raise

    def _range(self, index: Optional[str], attribute: str, value: str,
               start: datetime, end: datetime) -> list[DetectionModel]:
        low, high = keys.detection_range(start, end)
        kwargs = {
            "KeyConditionExpression": Key(attribute).eq(value) & Key("detection_sk").between(low, high),
        }
        if index:
            kwargs["IndexName"] = index
        return self._query(**kwargs)

    def list_by_camera(self, camera_id: str, start: datetime, end: datetime) -> list[DetectionModel]:
        return self._range(None, "camera_id", camera_id, start, end)

    def list_by_zone(self, zone_id: str, start: datetime, end: datetime) -> list[DetectionModel]:
        return self._range(BY_ZONE, "zone_id", zone_id, start, end)

    def list_by_site(self, site_id: str, start: datetime, end: datetime) -> list[DetectionModel]:
        return self._range(BY_SITE, "site_id", site_id, start, end)
