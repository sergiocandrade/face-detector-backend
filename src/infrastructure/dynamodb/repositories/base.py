from __future__ import annotations

import logging
from typing import Any, Generic, Optional, TypeVar

from boto3.dynamodb.conditions import Key
from pydantic import BaseModel

from infrastructure.dynamodb import mappers

M = TypeVar("M", bound=BaseModel)

logger = logging.getLogger(__name__)


class BaseRepository(Generic[M]):
    """Shared access for a table holding one model. Subclasses set `model`."""

    model: type[M]

    def __init__(self, table):
        self.table = table

    def _put(self, model: M, **kwargs: Any) -> None:
        self.table.put_item(Item=mappers.to_item(model), **kwargs)

    def _get(self, **key: str) -> Optional[M]:
        item = self.table.get_item(Key=key).get("Item")
        return mappers.from_item(self.model, item) if item else None

    def _delete(self, **key: str) -> None:
        self.table.delete_item(Key=key)

    def _query(self, skip_invalid: bool = False, **kwargs: Any) -> list[M]:
        """Run a query and follow pagination until all pages are read."""
        return self._paginate(self.table.query, skip_invalid, **kwargs)

    def _scan(self) -> list[M]:
        return self._paginate(self.table.scan, False)

    def _by_index(self, index: str, attribute: str, value: str,
                  skip_invalid: bool = False) -> list[M]:
        return self._query(skip_invalid, IndexName=index,
                           KeyConditionExpression=Key(attribute).eq(value))

    def _paginate(self, operation, skip_invalid: bool, **kwargs: Any) -> list[M]:
        """skip_invalid: log and leave out items that don't fit the model instead of raising."""
        results: list[M] = []
        while True:
            page = operation(**kwargs)
            for item in page.get("Items", []):
                try:
                    results.append(mappers.from_item(self.model, item))
                except ValueError:
                    if not skip_invalid:
                        raise
                    logger.warning("Skipping malformed %s item", self.model.__name__, exc_info=True)
            last = page.get("LastEvaluatedKey")
            if not last:
                return results
            kwargs["ExclusiveStartKey"] = last
