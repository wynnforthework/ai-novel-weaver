"""
测试模型选择仪表板的Web界面
"""
import os
import sys
import uvicorn
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from app.core.model_selection.dashboard_web import router as dashboard_router
from app.services.llm_service import LLMService
from app.core.model_selection.dashboard import ModelSelectionDashboard

def generate_test_data():
    """生成测试数据"""
    print("生成测试数据...")
    
    # 初始化LLM服务和仪表板
    llm_service = LLMService()
    
    # 为三个测试小说生成仪表板
    for novel_id in [1, 2, 3]:
        dashboard = ModelSelectionDashboard(llm_service, novel_id=novel_id)
        
        # 生成模拟数据
        from test_dashboard import generate_mock_data
        generate_mock_data(dashboard, num_records=50)
        
        # 生成仪表板
        dashboard_files = dashboard.generate_dashboard()
        
        # 生成分析结果
        analysis = dashboard.analyze_model_selection_patterns()
        analysis_path = os.path.join(dashboard.dashboard_dir, 'analysis.json')
        with open(analysis_path, 'w', encoding='utf-8') as f:
            import json
            json.dump(analysis, f, ensure_ascii=False, indent=2)
        
        # 生成推荐结果
        recommendations = dashboard.recommend_model_adjustments()
        recommendations_path = os.path.join(dashboard.dashboard_dir, 'recommendations.json')
        with open(recommendations_path, 'w', encoding='utf-8') as f:
            import json
            json.dump(recommendations, f, ensure_ascii=False, indent=2)
        
        print(f"为小说 {novel_id} 生成了仪表板和分析数据")

def start_web_server():
    """启动Web服务器"""
    # 创建FastAPI应用
    app = FastAPI(title="模型选择仪表板")
    
    # 添加仪表板路由
    app.include_router(dashboard_router)
    
    # 启动服务器
    uvicorn.run(app, host="127.0.0.1", port=8000)

if __name__ == "__main__":
    print("=== 测试模型选择仪表板的Web界面 ===\n")
    
    # 生成测试数据
    generate_test_data()
    
    # 启动Web服务器
    print("\n启动Web服务器，请访问 http://127.0.0.1:8000/model-dashboard/ 查看仪表板")
    start_web_server()