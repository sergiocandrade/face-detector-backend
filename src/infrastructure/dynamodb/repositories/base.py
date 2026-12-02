from __future__ import annotations

from typing import Any, Generic, Optional, TypeVar

from boto3.dynamodb.conditions import Key
from pydantic import BaseModel

from infrastructure.dynamodb import mappers

M = TypeVar("M", bound=BaseModel)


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

    def _query(self, **kwargs: Any) -> list[M]:
        """Run a query and follow pagination until all pages are read."""
        return self._paginate(self.table.query, **kwargs)

    def _scan(self) -> list[M]:
        return self._paginate(self.table.scan)

    def _by_index(self, index: str, attribute: str, value: str) -> list[M]:
        return self._query(IndexName=index, KeyConditionExpression=Key(attribute).eq(value))

    def _paginate(self, operation, **kwargs: Any) -> list[M]:
        results: list[M] = []
        while True:
            page = operation(**kwargs)
            results.extend(mappers.from_item(self.model, i) for i in page.get("Items", []))
            last = page.get("LastEvaluatedKey")
            if not last:
                return results
            kwargs["ExclusiveStartKey"] = last
