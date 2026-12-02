"""
API Gateway Lambda that does the same as POST /edge/detection/ in the BFF.

Works with REST APIs (payload v1) and HTTP APIs (payload v2).
Request:  header X-Node-Token, JSON body as in DetectionRequest (image is base64).
Response: 201 with DetectionResponse, or {"detail": ...} with 401/400/404/422/500.
"""

from __future__ import annotations

import base64
import json
import logging
from typing import Any

from pydantic import ValidationError

from presentation.apis.bff.containers import Container
from presentation.apis.bff.dtos.edge.detection import DetectionRequest, DetectionResponse
from presentation.http_errors import to_http_error

NODE_TOKEN_HEADER = "x-node-token"

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Built once per Lambda instance and reused by warm invocations (boto3 clients, settings).
container = Container()


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    try:
        headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}

        # Same order as the FastAPI route: malformed JSON (422), then the token (401),
        # then the body's fields (422).
        data, errors = _parse_json(_body(event))
        if errors:
            return _response(422, {"detail": errors})

        auth = container.node_authentication_service()
        node = auth.authenticate(headers.get(NODE_TOKEN_HEADER))

        request, errors = _validate(data)
        if errors:
            return _response(422, {"detail": errors})

        detection = container.receive_detection_use_case().execute(
            node_id=node.node_id,
            camera_id=request.camera_id,
            confidence=request.confidence,
            detected_at=request.detected_at,
            image=request.image,
        )
        body = DetectionResponse(id=detection.detection_id, created_at=detection.received_at)
        return _response(201, body.model_dump(mode="json"))

    except Exception as error:
        known = to_http_error(error)
        if known is None:
            logger.exception(f"Unhandled error in post_detection {str(error)}")
            return _response(500, {"detail": "Internal Server Error"})
        status_code, detail = known
        return _response(status_code, {"detail": detail})


_MISSING = object()


def _parse_json(body: str) -> tuple[Any, list[dict[str, Any]]]:
    """Errors use the same shape FastAPI returns for a 422."""
    if not body:
        return _MISSING, []
    try:
        return json.loads(body), []
    except json.JSONDecodeError as error:
        return None, [{"type": "json_invalid", "loc": ["body", error.pos], "msg": "JSON decode error",
                       "input": {}, "ctx": {"error": error.msg}}]


def _validate(data: Any) -> tuple[DetectionRequest | None, list[dict[str, Any]]]:
    if data is _MISSING:
        return None, [{"type": "missing", "loc": ["body"], "msg": "Field required", "input": None}]
    if not isinstance(data, dict):
        return None, [{"type": "model_attributes_type", "loc": ["body"],
                       "msg": "Input should be a valid dictionary or object to extract fields from",
                       "input": data}]
    try:
        return DetectionRequest.model_validate(data), []
    except ValidationError as error:
        errors = json.loads(error.json(include_url=False))
        for e in errors:
            e["loc"] = ["body", *e["loc"]]
        return None, errors


def _body(event: dict[str, Any]) -> str:
    body = event.get("body") or ""
    if event.get("isBase64Encoded"):
        body = base64.b64decode(body).decode("utf-8")
    return body


def _response(status_code: int, payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload),
    }
