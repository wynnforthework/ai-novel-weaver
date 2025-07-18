from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware

from .db.session import engine
from .db.models import memory as memory_model # Import memory models first
from .models import novel as novel_model  # Import directly from models
# from .models import character as character_model  # Import character models
from .db.models import inspiration as inspiration_model # Import the new model
from .db.models import task as task_model # Import task models

# This creates the database tables based on our models.
# It should be called once when the application starts.
memory_model.Base.metadata.create_all(bind=engine)
novel_model.Base.metadata.create_all(bind=engine)
# character_model.Base.metadata.create_all(bind=engine)
inspiration_model.Base.metadata.create_all(bind=engine)
task_model.Base.metadata.create_all(bind=engine)


from .api.v1 import novels, chapters, workspace, assistant, database, pipeline, novel_structure, llm_models, auto_novel
# from .api.v1 import visualizations
# from .api.v1 import characters

app = FastAPI(
    title="AI Novel Weaver API",
    description="An API for an AI-powered collaborative novel writing application.",
    version="1.0.0"
)

# CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Allows the Next.js frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Router for versioning
api_router = APIRouter()

api_router.include_router(novels.router, prefix="/novels", tags=["Novels"])
api_router.include_router(chapters.router, prefix="/chapters", tags=["Chapters"])
api_router.include_router(workspace.router, prefix="/workspace", tags=["Workspace"])
api_router.include_router(assistant.router, prefix="/assistant", tags=["Assistant"])
api_router.include_router(database.router, prefix="/database", tags=["Database"])
api_router.include_router(pipeline.router, prefix="/pipeline", tags=["Pipeline"])
api_router.include_router(novel_structure.router, prefix="/structure", tags=["Novel Structure"])
api_router.include_router(llm_models.router, prefix="/llm", tags=["LLM Models"])
api_router.include_router(auto_novel.router, prefix="/auto-novel", tags=["Auto Novel"])
# api_router.include_router(visualizations.router, prefix="/visualizations", tags=["Visualizations"])
# api_router.include_router(characters.router, prefix="/novels", tags=["Characters"])

# 导入任务API
from .api.v1 import tasks
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])

app.include_router(api_router, prefix="/api/v1")

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to the AI Novel Weaver API"} 