"""Convert models to DynamoDB items and back. Items hold the model's fields as-is."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any, TypeVar

from pydantic import BaseModel

from infrastructure.dynamodb import keys

M = TypeVar("M", bound=BaseModel)


def _to_dynamo(value: Any) -> Any:
    if isinstance(value, datetime):
        return keys.utc_iso(value)
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, float):
        # DynamoDB rejects Python floats; str() avoids binary float noise.
        return Decimal(str(value))
    return value


def _from_dynamo(value: Any) -> Any:
    # boto3 returns every number as Decimal.
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    return value


def to_item(model: BaseModel, **extra: Any) -> dict[str, Any]:
    """None values are dropped: DynamoDB can't index None, and it keeps sparse indexes sparse."""
    item = {k: _to_dynamo(v) for k, v in model.model_dump().items()}
    item.update(extra)
    return {k: v for k, v in item.items() if v is not None}


def from_item(model_cls: type[M], item: dict[str, Any]) -> M:
    """Raises pydantic ValidationError (a ValueError) if the item doesn't fit the model."""
    fields = model_cls.model_fields
    return model_cls.model_validate({k: _from_dynamo(v) for k, v in item.items() if k in fields})
