from fastapi import Depends, FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from . import models
from .database import Base, engine
from .routers import events, participants, registrations
from .utils.fault_injection import maybe_inject_fault


app = FastAPI(
    title="Event Manager API",
    description="A teaching project for Git, Docker and CI/CD",
    version="1.0.0"
)

from fastapi.middleware.cors import CORSMiddleware 
app.add_middleware(
CORSMiddleware,
allow_origins=["*"], # Permitted origins for development
allow_credentials=True,
allow_methods=["*"],
allow_headers=["*"],
)

# Initialize Prometheus Middleware
instrumentator = Instrumentator(
should_group_status_codes=False,
should_ignore_untemplated=True,
should_respect_env_var=True,
)
instrumentator.instrument(app).expose(app, endpoint='/metrics')

Base.metadata.create_all(bind=engine)


app.include_router(events.router, dependencies=[Depends(maybe_inject_fault)])
app.include_router(participants.router)
app.include_router(registrations.router)

@app.get("/")
def root():
    return {
        "message": "Welcome to Event Manager API"
    }