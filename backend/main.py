
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from a2ui_service.surfaces import (
    create_demo_surface,
    update_demo_surface
)

from a2ui_service.actions import (
    A2UIActionRequest,
    handle_action
)


app = FastAPI(
    title="Agent for Analytics",
    description="AI-powered conversational analytics using A2UI",
    version="0.1.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def root():
    return {"message": "Welcome to Agent for Analytics"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "analytics-backend"
    }


@app.get("/api/a2ui/demo")
def a2ui_demo():
    return create_demo_surface()


@app.get("/api/a2ui/demo/update")
def a2ui_demo_update():
    return update_demo_surface()


@app.post("/api/a2ui/actions")
def a2ui_actions(request: A2UIActionRequest):
    return handle_action(request)
