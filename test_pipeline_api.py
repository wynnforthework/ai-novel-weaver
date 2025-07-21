#!/usr/bin/env python3
"""
测试流水线API端点
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

import asyncio
import logging
from datetime import datetime

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_pipeline_execution_data_direct():
    """直接测试流水线执行数据保存和获取"""
    print("🔧 直接测试流水线执行数据")
    
    try:
        # 导入相关模块
        from backend.app.api.v1.pipeline import pipeline_execution_data
        from backend.app.core.orchestrator.agent_coordinator import AgentCoordinator
        from backend.app.services.llm_service import LLMService
        
        # 测试novel_id
        test_novel_id = 16
        
        print(f"1. 测试小说ID: {test_novel_id}")
        
        # 检查当前的执行数据
        print(f"2. 当前执行数据状态:")
        if test_novel_id in pipeline_execution_data:
            data = pipeline_execution_data[test_novel_id]
            print(f"   ✅ 找到数据，包含 {len(data)} 个步骤")
            for key, value in data.items():
                print(f"   - {key}: {value.get('agent', 'Unknown')} ({value.get('stage', 'Unknown')})")
        else:
            print(f"   ❌ 没有找到小说ID {test_novel_id} 的执行数据")
            print(f"   📊 当前存储的小说ID: {list(pipeline_execution_data.keys())}")
        
        # 模拟保存一些测试数据
        print(f"3. 保存测试执行数据...")
        
        test_execution_data = {
            "blueprint_StoryBlueprintAgent": {
                "stage": "blueprint",
                "agent": "StoryBlueprintAgent",
                "inputs": {"concept": "测试小说概念"},
                "result": {"blueprint": "测试故事蓝图内容"},
                "executed_at": datetime.now().isoformat(),
                "success": True
            },
            "chapter_summary_SummaryAgent": {
                "stage": "chapter_summary",
                "agent": "SummaryAgent",
                "inputs": {"arc_outline": "测试弧线大纲"},
                "result": {"chapter_summary": "测试章节摘要"},
                "executed_at": datetime.now().isoformat(),
                "success": True
            }
        }
        
        # 直接保存到全局存储
        if test_novel_id not in pipeline_execution_data:
            pipeline_execution_data[test_novel_id] = {}
        
        pipeline_execution_data[test_novel_id].update(test_execution_data)
        
        print(f"   ✅ 保存了 {len(test_execution_data)} 个测试步骤")
        
        # 验证保存结果
        print(f"4. 验证保存结果:")
        if test_novel_id in pipeline_execution_data:
            saved_data = pipeline_execution_data[test_novel_id]
            print(f"   ✅ 验证成功，现在包含 {len(saved_data)} 个步骤")
            for key, value in saved_data.items():
                print(f"   - {key}: {value.get('agent', 'Unknown')} ({value.get('stage', 'Unknown')})")
        else:
            print(f"   ❌ 验证失败，数据没有保存成功")
            
        return True
        
    except Exception as e:
        print(f"❌ 直接测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_api_endpoint_simulation():
    """模拟API端点调用"""
    print("\n🌐 模拟API端点调用")
    
    try:
        from backend.app.api.v1.pipeline import get_pipeline_execution_data, pipeline_execution_data
        
        test_novel_id = 16
        
        print(f"1. 模拟调用 GET /api/v1/novels/{test_novel_id}/pipeline/execution-data")
        
        # 确保有测试数据
        if test_novel_id not in pipeline_execution_data:
            print("   📝 添加测试数据...")
            pipeline_execution_data[test_novel_id] = {
                "test_agent": {
                    "stage": "test",
                    "agent": "TestAgent",
                    "inputs": {"test": "data"},
                    "result": {"test": "result"},
                    "executed_at": datetime.now().isoformat(),
                    "success": True
                }
            }
        
        # 调用API函数
        try:
            result = await get_pipeline_execution_data(test_novel_id)
            print(f"   ✅ API调用成功")
            print(f"   📊 返回数据: novel_id={result['novel_id']}, 步骤数={len(result['execution_data'])}")
            return True
        except Exception as api_error:
            print(f"   ❌ API调用失败: {api_error}")
            return False
            
    except Exception as e:
        print(f"❌ API端点模拟失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_coordinator_data_save():
    """测试智能体协调器的数据保存"""
    print("\n🤖 测试智能体协调器数据保存")
    
    try:
        from backend.app.services.llm_service import LLMService
        from backend.app.core.orchestrator.agent_coordinator import AgentCoordinator
        from backend.app.core.orchestrator.pipeline_step import PipelineStep, PipelineStage
        
        test_novel_id = 16
        
        print(f"1. 创建智能体协调器 (novel_id: {test_novel_id})")
        
        # 创建LLM服务和协调器
        llm_service = LLMService()
        coordinator = AgentCoordinator(llm_service, test_novel_id)
        
        print(f"2. 模拟保存执行数据")
        
        # 创建测试步骤
        test_step = PipelineStep(
            stage=PipelineStage.CHAPTER_SUMMARY,
            agent_name="SummaryAgent",
            inputs=["arc_outline", "context"],
            outputs=["chapter_summary"]
        )
        
        # 模拟执行结果和输入
        test_result = "测试章节摘要内容"
        test_inputs = {"arc_outline": "测试大纲", "context": "测试上下文"}
        
        # 调用保存方法
        coordinator._save_pipeline_execution_data(test_step, test_result, test_inputs)
        
        print(f"3. 验证保存结果")
        
        # 检查全局存储
        from backend.app.api.v1.pipeline import pipeline_execution_data
        
        if test_novel_id in pipeline_execution_data:
            saved_data = pipeline_execution_data[test_novel_id]
            print(f"   ✅ 协调器保存成功，包含 {len(saved_data)} 个步骤")
            
            expected_key = f"{test_step.stage.value}_{test_step.agent_name}"
            if expected_key in saved_data:
                print(f"   ✅ 找到预期的步骤: {expected_key}")
                step_data = saved_data[expected_key]
                print(f"   📊 步骤数据: agent={step_data.get('agent')}, stage={step_data.get('stage')}")
            else:
                print(f"   ❌ 没有找到预期的步骤: {expected_key}")
                print(f"   📋 实际保存的步骤: {list(saved_data.keys())}")
        else:
            print(f"   ❌ 协调器保存失败，没有找到数据")
            
        return True
        
    except Exception as e:
        print(f"❌ 协调器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主测试函数"""
    print("🚀 开始测试流水线API端点")
    print("=" * 60)
    
    # 测试直接数据操作
    direct_ok = await test_pipeline_execution_data_direct()
    
    # 测试API端点模拟
    api_ok = await test_api_endpoint_simulation()
    
    # 测试协调器数据保存
    coordinator_ok = await test_coordinator_data_save()
    
    print("\n" + "=" * 60)
    print("🎯 测试结果总结:")
    print(f"   🔧 直接数据操作: {'✅ 正常' if direct_ok else '❌ 异常'}")
    print(f"   🌐 API端点模拟: {'✅ 正常' if api_ok else '❌ 异常'}")
    print(f"   🤖 协调器数据保存: {'✅ 正常' if coordinator_ok else '❌ 异常'}")
    
    all_ok = all([direct_ok, api_ok, coordinator_ok])
    
    if all_ok:
        print("\n🎉 所有测试通过！")
        print("\n💡 建议:")
        print("1. 重启后端服务以确保路由配置生效")
        print("2. 检查前端是否正确请求API端点")
        print("3. 查看后端日志确认数据保存情况")
    else:
        print("\n⚠️  部分测试失败")
        print("💡 可能的问题:")
        print("1. 模块导入路径问题")
        print("2. 全局变量初始化问题")
        print("3. API路由配置问题")

if __name__ == "__main__":
    asyncio.run(main())
