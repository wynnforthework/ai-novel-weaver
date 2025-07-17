"""
模型选择仪表板的Web界面，用于展示模型选择的分析结果和可视化图表
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from ..model_selection.dashboard import ModelSelectionDashboard
from ...services.llm_service import LLMService

logger = logging.getLogger(__name__)

# 创建API路由
router = APIRouter(prefix="/model-dashboard", tags=["model-dashboard"])

# 创建模板引擎
templates_dir = os.path.join(os.path.dirname(__file__), "templates")
os.makedirs(templates_dir, exist_ok=True)

# 创建静态文件目录
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)

# 初始化模板引擎
templates = Jinja2Templates(directory=templates_dir)

# 创建仪表板缓存
dashboard_cache = {}

@router.get("/", response_class=HTMLResponse)
async def get_dashboard_home(request: Request):
    """获取仪表板主页"""
    return templates.TemplateResponse(
        "dashboard_home.html",
        {"request": request, "title": "模型选择仪表板"}
    )

@router.get("/novel/{novel_id}", response_class=HTMLResponse)
async def get_novel_dashboard(request: Request, novel_id: int):
    """获取特定小说的仪表板"""
    # 检查仪表板是否已经生成
    dashboard_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations', f'novel_{novel_id}', 'dashboard')
    dashboard_html = os.path.join(dashboard_dir, 'dashboard.html')
    
    if os.path.exists(dashboard_html):
        with open(dashboard_html, 'r', encoding='utf-8') as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    else:
        # 如果仪表板不存在，则生成一个新的
        try:
            llm_service = LLMService()
            dashboard = ModelSelectionDashboard(llm_service, novel_id=novel_id)
            dashboard_files = dashboard.generate_dashboard()
            
            # 缓存仪表板
            dashboard_cache[novel_id] = dashboard
            
            with open(dashboard_html, 'r', encoding='utf-8') as f:
                html_content = f.read()
            return HTMLResponse(content=html_content)
        except Exception as e:
            logger.error(f"Failed to generate dashboard for novel {novel_id}: {e}")
            return templates.TemplateResponse(
                "error.html",
                {"request": request, "title": "错误", "message": f"生成仪表板失败: {str(e)}"}
            )

@router.get("/novel/{novel_id}/chart/{chart_type}")
async def get_chart(novel_id: int, chart_type: str):
    """获取特定图表"""
    dashboard_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations', f'novel_{novel_id}', 'dashboard')
    
    chart_paths = {
        "model_usage": os.path.join(dashboard_dir, 'model_usage.png'),
        "task_complexity": os.path.join(dashboard_dir, 'task_complexity.png'),
        "selection_timeline": os.path.join(dashboard_dir, 'selection_timeline.png')
    }
    
    if chart_type in chart_paths and os.path.exists(chart_paths[chart_type]):
        return FileResponse(chart_paths[chart_type])
    else:
        raise HTTPException(status_code=404, detail=f"Chart {chart_type} not found")

@router.get("/novel/{novel_id}/data")
async def get_dashboard_data(novel_id: int):
    """获取仪表板数据"""
    dashboard_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations', f'novel_{novel_id}', 'dashboard')
    summary_path = os.path.join(dashboard_dir, 'dashboard_summary.json')
    
    if os.path.exists(summary_path):
        with open(summary_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return JSONResponse(content=data)
    else:
        raise HTTPException(status_code=404, detail=f"Dashboard data for novel {novel_id} not found")

@router.get("/novel/{novel_id}/analysis")
async def get_analysis(novel_id: int):
    """获取模型选择分析结果"""
    dashboard_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations', f'novel_{novel_id}', 'dashboard')
    analysis_path = os.path.join(dashboard_dir, 'analysis.json')
    
    if os.path.exists(analysis_path):
        with open(analysis_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return JSONResponse(content=data)
    else:
        # 如果分析结果不存在，则生成一个新的
        if novel_id in dashboard_cache:
            dashboard = dashboard_cache[novel_id]
            analysis = dashboard.analyze_model_selection_patterns()
            
            # 保存分析结果
            os.makedirs(os.path.dirname(analysis_path), exist_ok=True)
            with open(analysis_path, 'w', encoding='utf-8') as f:
                json.dump(analysis, f, ensure_ascii=False, indent=2)
            
            return JSONResponse(content=analysis)
        else:
            raise HTTPException(status_code=404, detail=f"Dashboard for novel {novel_id} not found")

@router.get("/novel/{novel_id}/recommendations")
async def get_recommendations(novel_id: int):
    """获取模型调整建议"""
    dashboard_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations', f'novel_{novel_id}', 'dashboard')
    recommendations_path = os.path.join(dashboard_dir, 'recommendations.json')
    
    if os.path.exists(recommendations_path):
        with open(recommendations_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return JSONResponse(content=data)
    else:
        # 如果推荐结果不存在，则生成一个新的
        if novel_id in dashboard_cache:
            dashboard = dashboard_cache[novel_id]
            recommendations = dashboard.recommend_model_adjustments()
            
            # 保存推荐结果
            os.makedirs(os.path.dirname(recommendations_path), exist_ok=True)
            with open(recommendations_path, 'w', encoding='utf-8') as f:
                json.dump(recommendations, f, ensure_ascii=False, indent=2)
            
            return JSONResponse(content=recommendations)
        else:
            raise HTTPException(status_code=404, detail=f"Dashboard for novel {novel_id} not found")

# 创建模板文件
def create_template_files():
    """创建模板文件"""
    # 创建主页模板
    dashboard_home_html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
        }
        h1, h2 {
            color: #333;
        }
        .novel-list {
            margin: 20px 0;
        }
        .novel-item {
            padding: 10px;
            margin: 10px 0;
            background-color: #f9f9f9;
            border-radius: 5px;
            box-shadow: 0 0 5px rgba(0, 0, 0, 0.1);
        }
        .novel-item a {
            text-decoration: none;
            color: #0066cc;
            font-weight: bold;
        }
        .novel-item a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ title }}</h1>
        <p>选择一个小说查看其模型选择仪表板</p>
        
        <div class="novel-list">
            <div class="novel-item">
                <a href="/model-dashboard/novel/1">小说 #1</a>
            </div>
            <div class="novel-item">
                <a href="/model-dashboard/novel/2">小说 #2</a>
            </div>
            <div class="novel-item">
                <a href="/model-dashboard/novel/3">小说 #3</a>
            </div>
        </div>
    </div>
</body>
</html>
"""
    
    # 创建错误页面模板
    error_html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
        }
        h1 {
            color: #cc0000;
        }
        .error-message {
            padding: 10px;
            background-color: #ffeeee;
            border-left: 5px solid #cc0000;
            margin: 20px 0;
        }
        .back-link {
            margin-top: 20px;
        }
        .back-link a {
            text-decoration: none;
            color: #0066cc;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ title }}</h1>
        <div class="error-message">
            {{ message }}
        </div>
        <div class="back-link">
            <a href="/model-dashboard/">返回主页</a>
        </div>
    </div>
</body>
</html>
"""
    
    # 保存模板文件
    with open(os.path.join(templates_dir, 'dashboard_home.html'), 'w', encoding='utf-8') as f:
        f.write(dashboard_home_html)
    
    with open(os.path.join(templates_dir, 'error.html'), 'w', encoding='utf-8') as f:
        f.write(error_html)

# 创建模板文件
create_template_files()