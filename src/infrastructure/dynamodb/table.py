"""Table access and creation for the single face-detector table."""

import os

import boto3

TABLE_NAME_ENV = "FACE_DETECTOR_TABLE"
DEFAULT_TABLE_NAME = "face-detector"

GSI1 = "GSI1"
GSI2 = "GSI2"


def get_table(table_name: str | None = None, dynamodb_resource=None):
    """Return a boto3 Table. Name comes from FACE_DETECTOR_TABLE if not given."""
    name = table_name or os.environ.get(TABLE_NAME_ENV, DEFAULT_TABLE_NAME)
    resource = dynamodb_resource or boto3.resource("dynamodb")
    return resource.Table(name)


def table_definition(table_name: str = DEFAULT_TABLE_NAME) -> dict:
    """Arguments for dynamodb.create_table (also usable as a reference for IaC)."""
    return {
        "TableName": table_name,
        "BillingMode": "PAY_PER_REQUEST",
        "AttributeDefinitions": [
            {"AttributeName": a, "AttributeType": "S"}
            for a in ("PK", "SK", "GSI1PK", "GSI1SK", "GSI2PK", "GSI2SK")
        ],
        "KeySchema": [
            {"AttributeName": "PK", "KeyType": "HASH"},
            {"AttributeName": "SK", "KeyType": "RANGE"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": index,
                "KeySchema": [
                    {"AttributeName": f"{index}PK", "KeyType": "HASH"},
                    {"AttributeName": f"{index}SK", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            }
            for index in (GSI1, GSI2)
        ],
    }


def create_table(table_name: str = DEFAULT_TABLE_NAME, dynamodb_client=None) -> None:
    """Create the table and wait until it is active (for local/dev setup)."""
    client = dynamodb_client or boto3.client("dynamodb")
    client.create_table(**table_definition(table_name))
    client.get_waiter("table_exists").wait(TableName=table_name)
