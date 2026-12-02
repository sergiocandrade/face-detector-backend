"""
Models for the face detector.

Hierarchy:
    Organization -> Site -> Zone -> Camera -> Detection
                         -> Node (edge computer that processes cameras)

A Camera belongs to one Zone and is processed by one Node. The Node is kept
separate so a camera can be moved to another node without changing its id.

Parent ids are denormalized (e.g. a Camera also carries site_id and
organization_id) so records can be queried at any level without joins.
"""

from domain.models.camera import CameraModel
from domain.models.common import Model, Status, utc_now
from domain.models.detection import DetectionModel
from domain.models.node import Node
from domain.models.node_token import NodeTokenModel
from domain.models.organization import Organization
from domain.models.site import Site
from domain.models.zone import Zone

__all__ = [
    "CameraModel",
    "DetectionModel",
    "Model",
    "Node",
    "NodeTokenModel",
    "Organization",
    "Site",
    "Status",
    "Zone",
    "utc_now",
]
