"""
Key layout for the single DynamoDB table.

Entity        PK                 SK                     GSI1PK / GSI1SK              GSI2PK / GSI2SK
------------  -----------------  ---------------------  ---------------------------  ---------------------------
Organization  ORG#<org>          META                   ORGS / ORG#<org>             -
Site          SITE#<site>        META                   ORG#<org> / SITE#<site>      -
Zone          ZONE#<zone>        META                   SITE#<site> / ZONE#<zone>    -
Node          NODE#<node>        META                   SITE#<site> / NODE#<node>    -
Camera        CAMERA#<cam>       META                   ZONE#<zone> / CAMERA#<cam>   NODE#<node> / CAMERA#<cam>
Detection     CAMERA#<cam>       DET#<ts>#<id>          ZONE#<zone> / DET#<ts>#<id>  SITE#<site> / DET#<ts>#<id>

<ts> is the detection's generated time in UTC ISO 8601, so sort keys order by
time and can be range-queried with BETWEEN.
"""

from datetime import datetime, timezone

META = "META"
DET_PREFIX = "DET#"


def org(organization_id: str) -> str:
    return f"ORG#{organization_id}"


def site(site_id: str) -> str:
    return f"SITE#{site_id}"


def zone(zone_id: str) -> str:
    return f"ZONE#{zone_id}"


def node(node_id: str) -> str:
    return f"NODE#{node_id}"


def camera(camera_id: str) -> str:
    return f"CAMERA#{camera_id}"


ALL_ORGS = "ORGS"


def utc_iso(value: datetime) -> str:
    """Normalize to UTC so string order == time order."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def detection_sk(generated_at: datetime, detection_id: str) -> str:
    return f"{DET_PREFIX}{utc_iso(generated_at)}#{detection_id}"


def detection_range(start: datetime, end: datetime) -> tuple[str, str]:
    """Inclusive SK range covering every detection between start and end."""
    return f"{DET_PREFIX}{utc_iso(start)}", f"{DET_PREFIX}{utc_iso(end)}#￿"
