
from datetime import datetime
from typing import Any, Literal

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict

from .surfaces import update_demo_surface


class A2UIAction(BaseModel):
    name: str
    surfaceId: str
    sourceComponentId: str
    timestamp: datetime
    context: dict[str, Any]
    userMessage: str | None = None
    metadata: dict[str, Any] | None = None


class A2UIActionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: Literal["1.0"]
    action: A2UIAction


def handle_action(request: A2UIActionRequest):

    action = request.action

    print(f"Received action: {action.name}")
    print(f"Surface ID: {action.surfaceId}")
    print(f"Component ID: {action.sourceComponentId}")
    print(f"Context: {action.context}")

    if action.surfaceId != "analytics-demo":
        raise HTTPException(
            status_code=400,
            detail="Unknown surface"
        )

    if action.name == "refresh_data":

        if action.sourceComponentId != "refresh_button":
            raise HTTPException(
                status_code=400,
                detail="Invalid source component"
            )

        return update_demo_surface()

    raise HTTPException(
        status_code=400,
        detail=f"Unsupported action: {action.name}"
    )
