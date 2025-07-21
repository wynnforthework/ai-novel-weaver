#!/usr/bin/env python3
"""
测试流水线进度显示修复
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

import asyncio
import logging
from backend.app.services.task_manager import TaskManager, TaskType
from backend.app.db.session import SessionLocal
from backend.app.db.models.task import TaskStatus

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_progress_calculation():
    """测试进度计算逻辑"""
    print("🧪 测试进度计算逻辑")
    
    # 测试后端进度计算
    for step in range(1, 8):  # 1到7步
        progress = min(int((step / 7) * 100), 100)
        print(f"步骤 {step}/7 → 进度 {progress}%")
    
    # 测试前端步骤恢复
    print("\n🔄 测试前端步骤恢复")
    for progress in [14, 28, 42, 57, 71, 85, 100]:
        step_ceil = math.ceil((progress / 100) * 7)
        step_floor = math.floor((progress / 100) * 7)
        print(f"进度 {progress}% → 步骤 ceil:{step_ceil}, floor:{step_floor}")

async def test_task_progress():
    """测试任务进度更新"""
    print("\n📋 测试任务进度更新")
    
    db = SessionLocal()
    task_manager = TaskManager()
    
    try:
        # 创建测试任务
        task_id = await task_manager.create_task(
            db=db,
            task_type=TaskType.AUTO_NOVEL,
            title="测试任务",
            description="测试进度显示",
            parameters={"idea": "测试小说", "target_chapters": 3}
        )
        
        print(f"✅ 创建测试任务: {task_id}")
        
        # 模拟进度更新
        for step in range(1, 8):
            progress = min(int((step / 7) * 100), 100)
            message = f"执行步骤 {step}"
            
            # 创建增强的统计信息
            enhanced_stats = {
                'current_step_number': step,
                'total_steps': 7,
                'test_data': f'step_{step}'
            }
            
            task_manager.update_task_status(
                db, task_id, TaskStatus.RUNNING,
                progress, message, enhanced_stats
            )
            
            # 获取任务状态验证
            task = task_manager.get_task(db, task_id)
            print(f"步骤 {step}: 进度={task.progress}%, 消息='{task.current_step}', 结果={task.result}")
            
            await asyncio.sleep(0.1)  # 短暂延迟
        
        # 完成任务
        task_manager.update_task_status(
            db, task_id, TaskStatus.COMPLETED,
            100, "任务完成", {"success": True}
        )
        
        print("✅ 任务进度测试完成")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

async def test_pipeline_execution_data():
    """测试流水线执行数据保存"""
    print("\n🔧 测试流水线执行数据保存")
    
    # 模拟智能体协调器
    from backend.app.core.orchestrator.agent_coordinator import AgentCoordinator
    from backend.app.services.llm_service import LLMService
    
    try:
        # 创建模拟的LLM服务
        llm_service = LLMService()
        
        # 创建智能体协调器
        coordinator = AgentCoordinator(llm_service, novel_id=999)  # 使用测试novel_id
        
        # 模拟流水线步骤
        from backend.app.core.orchestrator.pipeline_step import PipelineStep, PipelineStage
        
        test_step = PipelineStep(
            stage=PipelineStage.CHAPTER_SUMMARY,
            agent_name="SummaryAgent",
            inputs=["arc_outline", "context"],
            outputs=["chapter_summary"]
        )
        
        # 模拟执行结果
        test_result = "测试章节摘要内容"
        test_inputs = {"arc_outline": "测试大纲", "context": "测试上下文"}
        
        # 测试保存执行数据
        coordinator._save_pipeline_execution_data(test_step, test_result, test_inputs)
        
        # 验证数据是否保存成功
        from backend.app.api.v1.pipeline import pipeline_execution_data
        
        if 999 in pipeline_execution_data:
            print("✅ 流水线执行数据保存成功")
            print(f"保存的数据: {pipeline_execution_data[999]}")
        else:
            print("❌ 流水线执行数据保存失败")
            
    except Exception as e:
        print(f"❌ 流水线测试失败: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """主测试函数"""
    print("🚀 开始测试流水线进度显示修复")
    
    import math
    globals()['math'] = math  # 为test_progress_calculation提供math模块
    
    await test_progress_calculation()
    await test_task_progress()
    await test_pipeline_execution_data()
    
    print("\n🎉 所有测试完成")

if __name__ == "__main__":
    asyncio.run(main())
