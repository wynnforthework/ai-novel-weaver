from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware

from .db.session import engine
# 导入所有模型以确保正确的关系映射
from .db.models import memory as memory_model # Import memory models first
from .models import novel as novel_model  # Import directly from models
from .db.models import inspiration as inspiration_model # Import the new model
from .db.models import task as task_model # Import task models

# 确保所有模型都被导入到同一个Base中
from .db.session import Base

# This creates the database tables based on our models.
# It should be called once when the application starts.
Base.metadata.create_all(bind=engine)


from .api.v1 import novels, chapters, workspace, database, pipeline, novel_structure, llm_models, auto_novel
from .api.v1 import book_analysis, characters, llm_settings, websocket, error_report, agent_data
from .api.endpoints import visualizations

app = FastAPI(
    title="AI Novel Weaver API",
    description="An API for an AI-powered collaborative novel writing application.",
    version="1.0.0"
)

# CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Next.js default port
        "http://localhost:3001",  # Alternative Next.js port
        "http://localhost:3002",  # Alternative Next.js port
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001", 
        "http://127.0.0.1:3002",
        "tauri://localhost",      # Tauri app
        "https://tauri.localhost", # Tauri app HTTPS
        "http://192.168.31.112:8000",  # 电脑IP地址
        "capacitor://localhost",  # Capacitor app
        "*",  # 允许所有来源（仅用于开发环境）
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Router for versioning
api_router = APIRouter()

api_router.include_router(novels.router, prefix="/novels", tags=["Novels"])
api_router.include_router(chapters.router, prefix="/chapters", tags=["Chapters"])
api_router.include_router(workspace.router, prefix="/workspace", tags=["Workspace"])
api_router.include_router(database.router, prefix="/database", tags=["Database"])
api_router.include_router(pipeline.router, prefix="", tags=["Pipeline"])  # 移除前缀，让pipeline.py中的路由直接生效
api_router.include_router(novel_structure.router, prefix="/structure", tags=["Novel Structure"])
api_router.include_router(llm_models.router, prefix="/llm", tags=["LLM Models"])
api_router.include_router(auto_novel.router, prefix="/auto-novel", tags=["Auto Novel"])
api_router.include_router(book_analysis.router, prefix="/book-analysis", tags=["Book Analysis"])
api_router.include_router(characters.router, prefix="/novels", tags=["Characters"])
api_router.include_router(llm_settings.router, prefix="/settings", tags=["LLM Settings"])

# 导入任务API
from .api.v1 import tasks
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])

# 添加WebSocket路由
api_router.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])

# 添加错误报告路由
api_router.include_router(error_report.router, prefix="", tags=["Error Report"])

# 添加智能体数据路由
api_router.include_router(agent_data.router, prefix="", tags=["Agent Data"])

# 添加可视化路由
api_router.include_router(visualizations.router, prefix="/visualizations", tags=["Visualizations"])

app.include_router(api_router, prefix="/api/v1")

@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to the AI Novel Weaver API"}

@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"} 
