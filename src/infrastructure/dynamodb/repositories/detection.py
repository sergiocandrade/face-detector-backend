from __future__ import annotations

from datetime import datetime
from typing import Optional

from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from domain.models import DetectionModel
from infrastructure.dynamodb import keys, mappers
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import GSI1, GSI2


class DynamoDBDetectionRepository(BaseRepository):
    def save(self, detection: DetectionModel) -> bool:
        """Insert once. S3 can deliver the same event twice, so duplicates are skipped."""
        try:
            self.table.put_item(
                Item=mappers.detection_to_item(detection),
                ConditionExpression="attribute_not_exists(PK)",
            )
            return True
        except ClientError as err:
            if err.response["Error"]["Code"] == "ConditionalCheckFailedException":
                return False
            raise

    def _range(self, index: Optional[str], pk: str,
               start: datetime, end: datetime) -> list[DetectionModel]:
        low, high = keys.detection_range(start, end)
        pk_attr, sk_attr = (f"{index}PK", f"{index}SK") if index else ("PK", "SK")
        kwargs = {
            "KeyConditionExpression": Key(pk_attr).eq(pk) & Key(sk_attr).between(low, high),
        }
        if index:
            kwargs["IndexName"] = index
        return self._query(mappers.item_to_detection, **kwargs)

    def list_by_camera(self, camera_id: str, start: datetime, end: datetime) -> list[DetectionModel]:
        return self._range(None, keys.camera(camera_id), start, end)

    def list_by_zone(self, zone_id: str, start: datetime, end: datetime) -> list[DetectionModel]:
        return self._range(GSI1, keys.zone(zone_id), start, end)

    def list_by_site(self, site_id: str, start: datetime, end: datetime) -> list[DetectionModel]:
        return self._range(GSI2, keys.site(site_id), start, end)
