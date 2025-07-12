from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db.session import engine
from .db.models import novel as novel_model

# This creates the database tables based on our models.
# It should be called once when the application starts.
novel_model.Base.metadata.create_all(bind=engine)

from .api.v1 import workspace
from .api.v1 import novels as novels_router
from .api.v1 import chapters as chapters_router
from .api.v1 import assistant as assistant_router

app = FastAPI(
    title="AI Novel Weaver API",
    description="API for the AI Novel Weaver application.",
    version="0.1.0",
)

# CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Allows the Next.js frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ok"}

# Include routers
app.include_router(workspace.router, prefix="/api/v1/workspace", tags=["Workspace"])
app.include_router(novels_router.router, prefix="/api/v1/novels", tags=["Novels"])
app.include_router(chapters_router.router, prefix="/api/v1/chapters", tags=["Chapters"])
app.include_router(assistant_router.router, prefix="/api/v1/assistant", tags=["Assistant"]) 