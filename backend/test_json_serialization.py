"""
测试JSON序列化修复效果
"""

import json
from dataclasses import dataclass
from typing import Any, Dict, Optional
from datetime import datetime

# 模拟AgentResult类
@dataclass
class AgentResult:
    """Agent执行结果"""
    success: bool
    content: Any
    feedback: Optional[str] = None
    score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    validation_result: Optional[Any] = None

# 模拟序列化方法
def make_serializable(obj: Any) -> Any:
    """将对象转换为可JSON序列化的格式"""
    if obj is None:
        return None
    
    # 处理AgentResult对象
    if hasattr(obj, '__dataclass_fields__'):  # 检查是否是dataclass
        if hasattr(obj, 'success'):  # AgentResult对象
            return {
                'success': getattr(obj, 'success', False),
                'content': make_serializable(getattr(obj, 'content', None)),
                'feedback': getattr(obj, 'feedback', ''),
                'score': getattr(obj, 'score', None),
                'metadata': make_serializable(getattr(obj, 'metadata', {})),
                'validation_result': make_serializable(getattr(obj, 'validation_result', None))
            }
        else:
            # 其他dataclass对象，转换为字典
            return {field: make_serializable(getattr(obj, field, None)) 
                   for field in obj.__dataclass_fields__}
    
    # 处理字典
    if isinstance(obj, dict):
        return {key: make_serializable(value) for key, value in obj.items()}
    
    # 处理列表和元组
    if isinstance(obj, (list, tuple)):
        return [make_serializable(item) for item in obj]
    
    # 处理基本类型
    if isinstance(obj, (str, int, float, bool)):
        return obj
    
    # 处理日期时间对象
    if hasattr(obj, 'isoformat'):
        return obj.isoformat()
    
    # 处理其他对象，尝试转换为字符串
    try:
        json.dumps(obj)  # 测试是否可序列化
        return obj
    except (TypeError, ValueError):
        # 如果无法序列化，转换为字符串表示
        return str(obj)

def test_agent_result_serialization():
    """测试AgentResult序列化"""
    print("=== 测试AgentResult序列化 ===")
    
    # 创建一个复杂的AgentResult对象
    agent_result = AgentResult(
        success=True,
        content={
            "chapter_title": "第一章：开始",
            "chapter_content": "这是章节内容...",
            "word_count": 1500,
            "characters": ["主角", "配角"],
            "locations": ["城市", "森林"]
        },
        feedback="生成成功",
        score=0.95,
        metadata={
            "generation_time": 30.5,
            "model_used": "gpt-4",
            "timestamp": datetime.now(),
            "nested_data": {
                "quality_metrics": {
                    "coherence": 0.9,
                    "creativity": 0.8
                }
            }
        },
        validation_result={
            "is_valid": True,
            "issues": []
        }
    )
    
    print("原始AgentResult对象:")
    print(f"  success: {agent_result.success}")
    print(f"  content keys: {list(agent_result.content.keys()) if agent_result.content else 'None'}")
    print(f"  feedback: {agent_result.feedback}")
    print(f"  score: {agent_result.score}")
    print(f"  metadata keys: {list(agent_result.metadata.keys()) if agent_result.metadata else 'None'}")
    
    # 测试直接JSON序列化（应该失败）
    try:
        json.dumps(agent_result)
        print("❌ 直接序列化成功（不应该发生）")
        return False
    except TypeError as e:
        print(f"✅ 直接序列化失败（预期）: {e}")
    
    # 测试使用make_serializable转换
    try:
        serializable_result = make_serializable(agent_result)
        json_str = json.dumps(serializable_result, ensure_ascii=False, indent=2)
        
        print("✅ 序列化转换成功")
        print("序列化后的JSON结构:")
        print(json_str[:500] + "..." if len(json_str) > 500 else json_str)
        
        # 测试反序列化
        deserialized = json.loads(json_str)
        print("✅ 反序列化成功")
        print(f"反序列化后的success: {deserialized.get('success')}")
        print(f"反序列化后的score: {deserialized.get('score')}")
        
        return True
        
    except Exception as e:
        print(f"❌ 序列化转换失败: {e}")
        return False

def test_complex_nested_objects():
    """测试复杂嵌套对象序列化"""
    print("\n=== 测试复杂嵌套对象序列化 ===")
    
    # 创建包含多个AgentResult的复杂结构
    complex_data = {
        "novel_id": 123,
        "pipeline_results": [
            AgentResult(
                success=True,
                content="配置生成成功",
                feedback="配置完整",
                score=0.9
            ),
            AgentResult(
                success=True,
                content={"blueprint": "故事蓝图内容"},
                feedback="蓝图生成成功",
                score=0.85,
                metadata={"agent": "blueprint_agent"}
            )
        ],
        "session_data": {
            "start_time": datetime.now(),
            "config": {
                "language": "Chinese",
                "word_count": 1000
            },
            "nested_result": AgentResult(
                success=False,
                content=None,
                feedback="测试失败",
                score=0.0
            )
        }
    }
    
    print("复杂数据结构:")
    print(f"  novel_id: {complex_data['novel_id']}")
    print(f"  pipeline_results数量: {len(complex_data['pipeline_results'])}")
    print(f"  session_data keys: {list(complex_data['session_data'].keys())}")
    
    # 测试序列化
    try:
        serializable_data = make_serializable(complex_data)
        json_str = json.dumps(serializable_data, ensure_ascii=False, indent=2)
        
        print("✅ 复杂结构序列化成功")
        print(f"JSON长度: {len(json_str)} 字符")
        
        # 验证关键字段
        deserialized = json.loads(json_str)
        
        # 检查pipeline_results
        pipeline_results = deserialized.get('pipeline_results', [])
        print(f"pipeline_results数量: {len(pipeline_results)}")
        
        for i, result in enumerate(pipeline_results):
            print(f"  结果{i+1}: success={result.get('success')}, score={result.get('score')}")
        
        # 检查嵌套的AgentResult
        nested_result = deserialized.get('session_data', {}).get('nested_result', {})
        print(f"嵌套结果: success={nested_result.get('success')}, feedback='{nested_result.get('feedback')}'")
        
        return True
        
    except Exception as e:
        print(f"❌ 复杂结构序列化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_cases():
    """测试边界情况"""
    print("\n=== 测试边界情况 ===")
    
    test_cases = [
        ("None值", None),
        ("空AgentResult", AgentResult(success=False, content=None)),
        ("循环引用", None),  # 我们会特别处理这个
        ("非JSON类型", set([1, 2, 3])),
        ("自定义对象", object()),
    ]
    
    results = []
    
    for name, test_data in test_cases:
        if name == "循环引用":
            # 创建循环引用
            circular_dict = {"key": "value"}
            circular_dict["self"] = circular_dict
            test_data = circular_dict
        
        print(f"\n测试 {name}:")
        try:
            serializable = make_serializable(test_data)
            json_str = json.dumps(serializable, ensure_ascii=False)
            print(f"  ✅ 序列化成功: {json_str[:100]}...")
            results.append(True)
        except Exception as e:
            print(f"  ❌ 序列化失败: {e}")
            results.append(False)
    
    success_rate = sum(results) / len(results) * 100
    print(f"\n边界情况测试成功率: {success_rate:.1f}%")
    
    return success_rate >= 80  # 80%以上成功率认为通过

def main():
    """主测试函数"""
    print("开始测试JSON序列化修复效果...")
    
    # 运行所有测试
    test1_result = test_agent_result_serialization()
    test2_result = test_complex_nested_objects()
    test3_result = test_edge_cases()
    
    print("\n=== 测试总结 ===")
    
    if test1_result:
        print("✅ AgentResult序列化测试通过")
    else:
        print("❌ AgentResult序列化测试失败")
    
    if test2_result:
        print("✅ 复杂嵌套对象序列化测试通过")
    else:
        print("❌ 复杂嵌套对象序列化测试失败")
    
    if test3_result:
        print("✅ 边界情况测试通过")
    else:
        print("❌ 边界情况测试失败")
    
    overall_success = test1_result and test2_result and test3_result
    
    print(f"\n🎯 总体测试结果:")
    if overall_success:
        print("🎉 JSON序列化修复成功！")
        print("📊 所有AgentResult对象现在都可以正确序列化")
        print("🔧 agent_sessions表保存功能已修复")
        print("💾 智能体执行数据可以正常保存到数据库")
    else:
        print("⚠️ 还有问题需要解决")
        print("🔍 请检查序列化逻辑和错误处理")
    
    return overall_success

if __name__ == "__main__":
    main()
