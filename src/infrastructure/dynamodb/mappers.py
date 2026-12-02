"""Convert models to DynamoDB items and back."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Optional

from domain.models import Camera, DetectionModel, Node, Organization, Site, Status, Zone
from infrastructure.dynamodb import keys

KEY_ATTRS = ("PK", "SK", "GSI1PK", "GSI1SK", "GSI2PK", "GSI2SK", "entity_type")


# ---- value helpers ---------------------------------------------------------

def _dt(value: Optional[datetime]) -> Optional[str]:
    return keys.utc_iso(value) if value else None


def _parse_dt(value: Optional[str]) -> Optional[datetime]:
    return datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


def _num(value: Optional[float]) -> Optional[Decimal]:
    # DynamoDB rejects Python floats; str() avoids binary float noise.
    return Decimal(str(value)) if value is not None else None


def _clean(item: dict[str, Any]) -> dict[str, Any]:
    """Drop None values: DynamoDB can't index None in key attributes."""
    return {k: v for k, v in item.items() if v is not None}


def _attrs(item: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in item.items() if k not in KEY_ATTRS}


# ---- Organization -----------------------------------------------------------

def organization_to_item(o: Organization) -> dict:
    return _clean({
        "PK": keys.org(o.organization_id), "SK": keys.META,
        "GSI1PK": keys.ALL_ORGS, "GSI1SK": keys.org(o.organization_id),
        "entity_type": "Organization",
        "organization_id": o.organization_id, "name": o.name,
        "status": o.status.value, "created_at": _dt(o.created_at),
    })


def item_to_organization(i: dict) -> Organization:
    a = _attrs(i)
    return Organization(
        organization_id=a["organization_id"], name=a["name"],
        status=Status(a["status"]), created_at=_parse_dt(a["created_at"]),
    )


# ---- Site -------------------------------------------------------------------

def site_to_item(s: Site) -> dict:
    return _clean({
        "PK": keys.site(s.site_id), "SK": keys.META,
        "GSI1PK": keys.org(s.organization_id), "GSI1SK": keys.site(s.site_id),
        "entity_type": "Site",
        "site_id": s.site_id, "organization_id": s.organization_id, "name": s.name,
        "address": s.address, "timezone": s.timezone,
        "status": s.status.value, "created_at": _dt(s.created_at),
    })


def item_to_site(i: dict) -> Site:
    a = _attrs(i)
    return Site(
        site_id=a["site_id"], organization_id=a["organization_id"], name=a["name"],
        address=a.get("address"), timezone=a.get("timezone", "UTC"),
        status=Status(a["status"]), created_at=_parse_dt(a["created_at"]),
    )


# ---- Zone -------------------------------------------------------------------

def zone_to_item(z: Zone) -> dict:
    return _clean({
        "PK": keys.zone(z.zone_id), "SK": keys.META,
        "GSI1PK": keys.site(z.site_id), "GSI1SK": keys.zone(z.zone_id),
        "entity_type": "Zone",
        "zone_id": z.zone_id, "site_id": z.site_id,
        "organization_id": z.organization_id, "name": z.name,
        "description": z.description,
        "status": z.status.value, "created_at": _dt(z.created_at),
    })


def item_to_zone(i: dict) -> Zone:
    a = _attrs(i)
    return Zone(
        zone_id=a["zone_id"], site_id=a["site_id"],
        organization_id=a["organization_id"], name=a["name"],
        description=a.get("description"),
        status=Status(a["status"]), created_at=_parse_dt(a["created_at"]),
    )


# ---- Node -------------------------------------------------------------------

def node_to_item(n: Node) -> dict:
    return _clean({
        "PK": keys.node(n.node_id), "SK": keys.META,
        "GSI1PK": keys.site(n.site_id), "GSI1SK": keys.node(n.node_id),
        "entity_type": "Node",
        "node_id": n.node_id, "site_id": n.site_id,
        "organization_id": n.organization_id, "name": n.name,
        "hostname": n.hostname, "software_version": n.software_version,
        "last_seen_at": _dt(n.last_seen_at),
        "status": n.status.value, "created_at": _dt(n.created_at),
    })


def item_to_node(i: dict) -> Node:
    a = _attrs(i)
    return Node(
        node_id=a["node_id"], site_id=a["site_id"],
        organization_id=a["organization_id"], name=a["name"],
        hostname=a.get("hostname"), software_version=a.get("software_version"),
        last_seen_at=_parse_dt(a.get("last_seen_at")),
        status=Status(a["status"]), created_at=_parse_dt(a["created_at"]),
    )


# ---- Camera -----------------------------------------------------------------

def camera_to_item(c: Camera) -> dict:
    return _clean({
        "PK": keys.camera(c.camera_id), "SK": keys.META,
        "GSI1PK": keys.zone(c.zone_id), "GSI1SK": keys.camera(c.camera_id),
        # Only indexed by node when it is assigned to one.
        "GSI2PK": keys.node(c.node_id) if c.node_id else None,
        "GSI2SK": keys.camera(c.camera_id) if c.node_id else None,
        "entity_type": "Camera",
        "camera_id": c.camera_id, "zone_id": c.zone_id, "site_id": c.site_id,
        "organization_id": c.organization_id, "node_id": c.node_id,
        "name": c.name, "stream_url": c.stream_url,
        "close_face_ratio": _num(c.close_face_ratio),
        "status": c.status.value, "created_at": _dt(c.created_at),
    })


def item_to_camera(i: dict) -> Camera:
    a = _attrs(i)
    ratio = a.get("close_face_ratio")
    return Camera(
        camera_id=a["camera_id"], zone_id=a["zone_id"], site_id=a["site_id"],
        organization_id=a["organization_id"], node_id=a.get("node_id"),
        name=a["name"], stream_url=a.get("stream_url"),
        close_face_ratio=float(ratio) if ratio is not None else None,
        status=Status(a["status"]), created_at=_parse_dt(a["created_at"]),
    )


# ---- Detection --------------------------------------------------------------

def detection_to_item(d: DetectionModel) -> dict:
    sk = keys.detection_sk(d.generated_at, d.detection_id)
    return _clean({
        "PK": keys.camera(d.camera_id), "SK": sk,
        "GSI1PK": keys.zone(d.zone_id), "GSI1SK": sk,
        "GSI2PK": keys.site(d.site_id), "GSI2SK": sk,
        "entity_type": "Detection",
        "detection_id": d.detection_id, "camera_id": d.camera_id,
        "zone_id": d.zone_id, "site_id": d.site_id,
        "organization_id": d.organization_id, "node_id": d.node_id,
        "bucket": d.bucket, "object_key": d.object_key,
        "count": d.count, "confidence": _num(d.confidence),
        "generated_at": _dt(d.generated_at), "received_at": _dt(d.received_at),
        "size_bytes": d.size_bytes,
    })


def item_to_detection(i: dict) -> DetectionModel:
    a = _attrs(i)
    size = a.get("size_bytes")
    return DetectionModel(
        detection_id=a["detection_id"], camera_id=a["camera_id"],
        zone_id=a["zone_id"], site_id=a["site_id"],
        organization_id=a["organization_id"], node_id=a.get("node_id"),
        bucket=a["bucket"], object_key=a["object_key"],
        count=int(a["count"]), confidence=float(a["confidence"]),
        generated_at=_parse_dt(a["generated_at"]),
        received_at=_parse_dt(a["received_at"]),
        size_bytes=int(size) if size is not None else None,
    )
