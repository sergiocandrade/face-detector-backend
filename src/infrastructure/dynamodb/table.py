"""
One DynamoDB table per domain model.

Table          Partition key     Sort key        Indexes (partition / sort)
-------------  ----------------  --------------  -----------------------------------------------
organizations  organization_id   -               -
sites          site_id           -               by_organization: organization_id / site_id
zones          zone_id           -               by_site: site_id / zone_id
nodes          node_id           -               by_site: site_id / node_id
cameras        camera_id         -               by_zone: zone_id / camera_id
                                                 by_node: node_id / camera_id (only assigned cameras)
detections     camera_id         detection_sk    by_zone: zone_id / detection_sk
                                                 by_site: site_id / detection_sk
node_tokens    token_hash        -               by_node: node_id / token_hash

Table names are "<prefix>-<table>", e.g. "face-detector-cameras".
detection_sk is "<generated_at UTC ISO>#<detection_id>" (see keys.py), so
detections sort by time and can be range-queried with BETWEEN.
node_tokens stores only the SHA-256 of each token, never the token itself.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import boto3

DEFAULT_PREFIX = "face-detector"

ORGANIZATIONS = "organizations"
SITES = "sites"
ZONES = "zones"
NODES = "nodes"
CAMERAS = "cameras"
DETECTIONS = "detections"
NODE_TOKENS = "node_tokens"

BY_ORGANIZATION = "by_organization"
BY_SITE = "by_site"
BY_ZONE = "by_zone"
BY_NODE = "by_node"


@dataclass(frozen=True)
class TableSpec:
    hash_key: str
    range_key: Optional[str] = None
    # index name -> (partition key, sort key)
    indexes: dict[str, tuple[str, Optional[str]]] = field(default_factory=dict)


TABLES: dict[str, TableSpec] = {
    ORGANIZATIONS: TableSpec("organization_id"),
    SITES: TableSpec("site_id", indexes={BY_ORGANIZATION: ("organization_id", "site_id")}),
    ZONES: TableSpec("zone_id", indexes={BY_SITE: ("site_id", "zone_id")}),
    NODES: TableSpec("node_id", indexes={BY_SITE: ("site_id", "node_id")}),
    CAMERAS: TableSpec("camera_id", indexes={
        BY_ZONE: ("zone_id", "camera_id"),
        BY_NODE: ("node_id", "camera_id"),
    }),
    DETECTIONS: TableSpec("camera_id", "detection_sk", indexes={
        BY_ZONE: ("zone_id", "detection_sk"),
        BY_SITE: ("site_id", "detection_sk"),
    }),
    NODE_TOKENS: TableSpec("token_hash", indexes={BY_NODE: ("node_id", "token_hash")}),
}


def table_name(table: str, prefix: str = DEFAULT_PREFIX) -> str:
    return f"{prefix}-{table}"


def get_table(table: str, prefix: str = DEFAULT_PREFIX, dynamodb_resource=None):
    """Return the boto3 Table for one of the TABLES."""
    resource = dynamodb_resource or boto3.resource("dynamodb")
    return resource.Table(table_name(table, prefix))


def table_definition(table: str, prefix: str = DEFAULT_PREFIX) -> dict:
    """Arguments for dynamodb.create_table (also usable as a reference for IaC)."""
    spec = TABLES[table]

    def schema(hash_key: str, range_key: Optional[str]) -> list[dict]:
        keys = [{"AttributeName": hash_key, "KeyType": "HASH"}]
        if range_key:
            keys.append({"AttributeName": range_key, "KeyType": "RANGE"})
        return keys

    attributes = {spec.hash_key, spec.range_key} | {
        a for pair in spec.indexes.values() for a in pair
    }
    definition = {
        "TableName": table_name(table, prefix),
        "BillingMode": "PAY_PER_REQUEST",
        "AttributeDefinitions": [
            {"AttributeName": a, "AttributeType": "S"} for a in sorted(attributes - {None})
        ],
        "KeySchema": schema(spec.hash_key, spec.range_key),
    }
    if spec.indexes:
        definition["GlobalSecondaryIndexes"] = [
            {"IndexName": name, "KeySchema": schema(*pair), "Projection": {"ProjectionType": "ALL"}}
            for name, pair in spec.indexes.items()
        ]
    return definition


def create_tables(prefix: str = DEFAULT_PREFIX, dynamodb_client=None) -> None:
    """Create every table that doesn't exist yet and wait until active (for local/dev setup)."""
    client = dynamodb_client or boto3.client("dynamodb")
    existing = set(client.list_tables()["TableNames"])
    for table in TABLES:
        name = table_name(table, prefix)
        if name not in existing:
            client.create_table(**table_definition(table, prefix))
    for table in TABLES:
        client.get_waiter("table_exists").wait(TableName=table_name(table, prefix))
