from __future__ import annotations

from typing import Callable, Optional, TypeVar

from boto3.dynamodb.conditions import Key

from infrastructure.dynamodb import keys
from infrastructure.dynamodb.table import get_table

T = TypeVar("T")


class BaseRepository:
    def __init__(self, table=None):
        self.table = table if table is not None else get_table()

    def _get_meta(self, pk: str, to_model: Callable[[dict], T]) -> Optional[T]:
        item = self.table.get_item(Key={"PK": pk, "SK": keys.META}).get("Item")
        return to_model(item) if item else None

    def _delete_meta(self, pk: str) -> None:
        self.table.delete_item(Key={"PK": pk, "SK": keys.META})

    def _query(self, to_model: Callable[[dict], T], **kwargs) -> list[T]:
        """Run a query and follow pagination until all pages are read."""
        results: list[T] = []
        while True:
            page = self.table.query(**kwargs)
            results.extend(to_model(i) for i in page.get("Items", []))
            last = page.get("LastEvaluatedKey")
            if not last:
                return results
            kwargs["ExclusiveStartKey"] = last

    def _children(self, index: str, parent_pk: str, prefix: str,
                  to_model: Callable[[dict], T]) -> list[T]:
        return self._query(
            to_model,
            IndexName=index,
            KeyConditionExpression=Key(f"{index}PK").eq(parent_pk)
            & Key(f"{index}SK").begins_with(prefix),
        )
