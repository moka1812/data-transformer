import io
from typing import Any, Dict

import pandas as pd
from fastapi import APIRouter, Depends, File, Form, UploadFile, Request

from app.exceptions import (
    InvalidCSVFile,
    InvalidPipelineFormat,
    RedisConnectionError,
    TransformationDisabled,
    TransformationNotFound,
)
from app.models import TransformPipeline, TransformResponse, TransformStatusResponse
from app.redis import get_redis
from app.transform import TRANSFORM_REGISTRY
from app.utils import is_transform_enabled, validate_column_exists
from app.auth import require_auth
from app.rate_limit import rate_limit

router = APIRouter()


@router.post("/transform", response_model=TransformResponse)
async def transform(
    request: Request,
    file: UploadFile = File(...),
    pipeline: str = Form(...),
    redis=Depends(get_redis),
    _: None = require_auth(),  # Cleaner authentication dependency
):
    # Apply rate limiting
    rate_limit("10/minute")(request)
    # Validate file type
    if not file.filename.lower().endswith(".csv"):
        raise InvalidCSVFile("Uploaded file is not a CSV file.")
    try:
        content = await file.read()
        df = pd.read_csv(io.StringIO(content.decode("utf-8")))
    except Exception as e:
        raise InvalidCSVFile(f"Failed to parse CSV: {str(e)}")

    # Parse pipeline
    try:
        pipeline_obj = TransformPipeline.model_validate_json(pipeline)
    except Exception as e:
        raise InvalidPipelineFormat(str(e))

    # Apply transformations
    for step in pipeline_obj.steps:
        name = step.name
        config = step.config or {}
        transform_fn = TRANSFORM_REGISTRY.get(name)
        if not transform_fn:
            raise TransformationNotFound(name)
        try:
            enabled = await is_transform_enabled(redis, name)
        except Exception as e:
            raise RedisConnectionError(
                f"Failed to check transformation status: {str(e)}"
            )

        if not enabled:
            raise TransformationDisabled(name)
        # Column validation before transform
        if name in ("filter", "uppercase", "lowercase"):
            column = config.get("column")
            if column is not None:
                validate_column_exists(df, column)
        elif name == "rename":
            old = config.get("old")
            if old is not None:
                validate_column_exists(df, old)
        df = transform_fn(df, config)

    return TransformResponse(data=df.to_dict(orient="records"))


@router.post("/transform/enable/{name}", response_model=TransformStatusResponse)
async def enable_transform(
    request: Request,
    name: str,
    redis=Depends(get_redis),
    _: None = require_auth(),  # Cleaner authentication dependency
):
    # Apply rate limiting
    rate_limit("5/minute")(request)
    if name not in TRANSFORM_REGISTRY:
        raise TransformationNotFound(name)
    try:
        await redis.set(f"transform:enabled:{name}", "1")
    except Exception as e:
        raise RedisConnectionError(f"Failed to enable transformation: {str(e)}")
    return TransformStatusResponse(name=name, enabled=True)


@router.post("/transform/disable/{name}", response_model=TransformStatusResponse)
async def disable_transform(
    request: Request,
    name: str,
    redis=Depends(get_redis),
    _: None = require_auth(),  # Cleaner authentication dependency
):
    # Apply rate limiting
    rate_limit("5/minute")(request)
    if name not in TRANSFORM_REGISTRY:
        raise TransformationNotFound(name)
    try:
        await redis.set(f"transform:enabled:{name}", "0")
    except Exception as e:
        raise RedisConnectionError(f"Failed to disable transformation: {str(e)}")
    return TransformStatusResponse(name=name, enabled=False)


@router.get("/transform/status/{name}", response_model=TransformStatusResponse)
async def transform_status(
    request: Request,
    name: str,
    redis=Depends(get_redis),
    _: None = require_auth(),  # Cleaner authentication dependency
):
    # Apply rate limiting
    rate_limit("30/minute")(request)
    if name not in TRANSFORM_REGISTRY:
        raise TransformationNotFound(name)
    try:
        enabled = await redis.get(f"transform:enabled:{name}")
    except Exception as e:
        raise RedisConnectionError(f"Failed to get transformation status: {str(e)}")
    return TransformStatusResponse(name=name, enabled=enabled != "0")


@router.get("/")
def read_root():
    return {"message": "Hello, FastAPI!"}


# Health check endpoint (no authentication required)
@router.get("/health")
def health_check():
    return {"status": "healthy"}


# Redis health check endpoint (no authentication required)
@router.get("/health/redis")
async def redis_health_check(redis=Depends(get_redis)):
    try:
        await redis.ping()
        return {"status": "healthy", "redis": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "redis": "disconnected", "error": str(e)}
