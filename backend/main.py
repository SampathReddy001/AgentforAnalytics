
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from data_service.schema_service import discover_schema
from a2ui_service.surfaces import (
    create_demo_surface,
    update_demo_surface
)

from a2ui_service.actions import (
    A2UIActionRequest,
    handle_action
)

from semantic_service.semantic_service import (
    get_semantic_context,
    validate_semantic_model
)

from semantic_service.integrity_service import (
    validate_integrity
)

from semantic_service.verified_query_service import (
    load_verified_queries,
    validate_queries
)

from api.analytics_routes import router as analytics_router


import httpx

from fastapi import HTTPException
from pydantic import ValidationError

from llm_service.ollama_client import (
    check_ollama_connection
)

from llm_service.sql_generator import (
    generate_sql
)

from llm_service.models import (
    SQLGenerationRequest
)



app = FastAPI(
    title="Agent for Analytics",
    description="AI-powered conversational analytics using A2UI",
    version="0.1.0"
)

app.include_router(analytics_router)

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


@app.get("/api/data/schema")
def data_schema():
    return discover_schema()

@app.get("/api/data/semantic")
def semantic_context():
    return get_semantic_context()


@app.get("/api/data/semantic/validate")
def semantic_validation():
    return validate_semantic_model()

@app.get("/api/data/integrity")
def data_integrity():
    return validate_integrity()


@app.get("/api/data/queries")
def verified_queries():
    return load_verified_queries()


@app.get("/api/data/queries/validate")
def verified_query_validation():
    return validate_queries()


@app.get("/api/llm/health")
def llm_health():

    return check_ollama_connection()


@app.post("/api/llm/generate-sql")
def llm_generate_sql(request: SQLGenerationRequest):

    try:

        return generate_sql(request.question)

    except httpx.TimeoutException as error:

        raise HTTPException(
            status_code=504,
            detail="Ollama request timed out."
        ) from error

    except httpx.HTTPError as error:

        raise HTTPException(
            status_code=503,
            detail="Unable to communicate with Ollama."
        ) from error

    except (ValidationError, ValueError, KeyError) as error:

        raise HTTPException(
            status_code=502,
            detail="The LLM returned an invalid response."
        ) from error
