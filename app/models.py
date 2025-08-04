from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TransformStep(BaseModel):
    name: str = Field(
        ..., description="Name of the transformation (e.g., filter, rename, uppercase)"
    )
    config: Optional[Dict[str, Any]] = Field(
        default_factory=dict, description="Configuration for the transformation step"
    )


class TransformPipeline(BaseModel):
    steps: List[TransformStep] = Field(
        ..., description="List of transformation steps to apply in order."
    )


# Response Models
class TransformResponse(BaseModel):
    data: List[Dict[str, Any]] = Field(
        ..., description="Transformed data as list of records"
    )


class TransformStatusResponse(BaseModel):
    name: str = Field(..., description="Name of the transformation")
    enabled: bool = Field(..., description="Whether the transformation is enabled")


class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error message")
    details: Optional[str] = Field(None, description="Additional error details")
