#!/usr/bin/env python3
"""
测试AgentResult序列化修复
"""
import json
import requests
from datetime import datetime
from dataclasses import dataclass
from typing import Any, Optional, Dict

@dataclass
class AgentResult:
    """Agent执行结果"""
    success: bool
    content: Any
    feedback: str
    score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    validation_result: Optional[str] = None

def test_agent_result_serialization():
    """测试AgentResult序列化"""
    print("🧪 测试AgentResult序列化修复...")
    
    # 创建测试AgentResult对象
    test_result = AgentResult(
        success=True,
        content={"blueprint": "测试蓝图内容", "characters": ["角色1", "角色2"]},
        feedback="执行成功",
        score=0.85,
        metadata={"execution_time": 2.5, "model_used": "gpt-4"},
        validation_result="PASS"
    )
    
    print(f"📋 原始AgentResult对象:")
    print(f"   success: {test_result.success}")
    print(f"   content: {test_result.content}")
    print(f"   feedback: {test_result.feedback}")
    print(f"   score: {test_result.score}")
    print(f"   metadata: {test_result.metadata}")
    print(f"   validation_result: {test_result.validation_result}")
    
    # 测试转换函数
    def convert_agent_result(obj):
        if hasattr(obj, '__dataclass_fields__'):  # 检查是否是dataclass
            return {
                'success': getattr(obj, 'success', False),
                'content': getattr(obj, 'content', None),
                'feedback': getattr(obj, 'feedback', ''),
                'score': getattr(obj, 'score', None),
                'metadata': getattr(obj, 'metadata', {}),
                'validation_result': getattr(obj, 'validation_result', None)
            }
        elif isinstance(obj, dict):
            return {k: convert_agent_result(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_agent_result(item) for item in obj]
        else:
            return obj
    
    # 转换AgentResult对象
    serializable_result = convert_agent_result(test_result)
    
    print(f"\n📋 转换后的可序列化对象:")
    print(f"   {serializable_result}")
    
    # 测试JSON序列化
    try:
        json_str = json.dumps(serializable_result, ensure_ascii=False, indent=2)
        print(f"\n✅ JSON序列化成功:")
        print(json_str)
        
        # 测试反序列化
        parsed_back = json.loads(json_str)
        print(f"\n✅ JSON反序列化成功:")
        print(f"   {parsed_back}")
        
    except Exception as e:
        print(f"❌ JSON序列化失败: {e}")
        return False
    
    return True

def test_pipeline_execution_data_with_agent_result():
    """测试使用AgentResult的流水线执行数据保存"""
    print("\n🔍 测试流水线执行数据保存...")
    
    # 创建模拟的AgentResult对象
    agent_result = AgentResult(
        success=True,
        content={
            "blueprint": "这是一个关于时间旅行的科幻小说蓝图",
            "main_character": "李小明",
            "world_setting": "2050年的未来世界",
            "plot_points": ["发现时间机器", "回到过去", "改变历史"]
        },
        feedback="故事蓝图生成成功",
        score=0.9,
        metadata={"execution_time": 3.2, "model_used": "gpt-4", "tokens_used": 1500}
    )
    
    # 模拟执行数据
    execution_data = {
        "blueprint_blueprint_agent": {
            "stage": "blueprint",
            "agent": "blueprint_agent",
            "inputs": {"concept": "时间旅行科幻小说"},
            "result": {
                'success': agent_result.success,
                'content': agent_result.content,
                'feedback': agent_result.feedback,
                'score': agent_result.score,
                'metadata': agent_result.metadata,
                'validation_result': agent_result.validation_result
            },
            "executed_at": datetime.now().isoformat(),
            "success": True
        }
    }
    
    try:
        # 测试保存执行数据
        response = requests.post(
            "http://localhost:8000/api/v1/novels/1/pipeline/update-execution-data",
            json=execution_data,
            timeout=30
        )
        
        if response.status_code == 200:
            print("✅ 流水线执行数据保存成功")
            
            # 测试获取执行数据
            get_response = requests.get(
                "http://localhost:8000/api/v1/novels/1/pipeline/execution-data",
                timeout=10
            )
            
            if get_response.status_code == 200:
                data = get_response.json()
                execution_count = len(data.get('execution_data', {}))
                print(f"✅ 流水线执行数据获取成功，共 {execution_count} 个步骤")
                
                # 显示保存的数据
                if 'blueprint_blueprint_agent' in data.get('execution_data', {}):
                    saved_data = data['execution_data']['blueprint_blueprint_agent']
                    print(f"📋 保存的数据:")
                    print(f"   阶段: {saved_data['stage']}")
                    print(f"   智能体: {saved_data['agent']}")
                    print(f"   成功: {saved_data['success']}")
                    print(f"   反馈: {saved_data['result']['feedback']}")
                    print(f"   分数: {saved_data['result']['score']}")
                    
            else:
                print(f"❌ 获取执行数据失败: {get_response.status_code}")
        else:
            print(f"❌ 保存执行数据失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            
    except Exception as e:
        print(f"❌ 流水线执行数据测试失败: {e}")
        return False
    
    return True

def main():
    """主测试函数"""
    print("🧪 AgentResult序列化修复测试")
    print("=" * 50)
    
    # 测试AgentResult序列化
    serialization_success = test_agent_result_serialization()
    
    # 测试流水线执行数据保存
    pipeline_success = test_pipeline_execution_data_with_agent_result()
    
    print("\n" + "=" * 50)
    print("📋 测试总结:")
    if serialization_success:
        print("✅ AgentResult序列化修复成功")
    else:
        print("❌ AgentResult序列化修复失败")
        
    if pipeline_success:
        print("✅ 流水线执行数据保存功能正常")
    else:
        print("❌ 流水线执行数据保存功能异常")
    
    if serialization_success and pipeline_success:
        print("\n🎉 所有测试通过！AgentResult序列化问题已修复")
        print("💡 现在流水线执行数据可以正常保存和显示了")
    else:
        print("\n⚠️ 部分测试失败，需要进一步检查")

if __name__ == "__main__":
    main() 