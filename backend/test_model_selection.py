"""
测试模型选择器
"""
import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.llm_service import LLMService, TaskType
from app.core.model_selection.model_selector import ModelSelector, ComplexityLevel

def test_model_selector():
    """测试模型选择器"""
    print("=== 测试模型选择器 ===\n")
    
    # 初始化LLM服务和模型选择器
    llm_service = LLMService()
    model_selector = ModelSelector(llm_service)
    
    # 测试场景
    test_scenarios = [
        {
            "name": "简单对话任务",
            "prompt": "你好，请介绍一下自己。",
            "context": "",
            "task_type": TaskType.DIALOGUE,
            "expected_output_length": 200,
            "creativity_required": False
        },
        {
            "name": "中等复杂度的创意写作",
            "prompt": "请写一个关于太空探险的短篇故事，包含一个意外转折。",
            "context": "故事背景是2150年，人类已经在火星建立了殖民地。",
            "task_type": TaskType.CREATIVE_WRITING,
            "expected_output_length": 1500,
            "creativity_required": True
        },
        {
            "name": "复杂的角色发展任务",
            "prompt": "为一个科幻小说创建一个复杂的反派角色，包括背景故事、动机、性格特点和成长弧线。",
            "context": "这个角色生活在一个资源匮乏的未来世界，曾经是一名科学家，但因为一次事故失去了家人。",
            "task_type": TaskType.CHARACTER_DEVELOPMENT,
            "expected_output_length": 2500,
            "creativity_required": True
        },
        {
            "name": "非常复杂的世界构建",
            "prompt": "创建一个完整的奇幻世界设定，包括魔法系统、种族、历史、地理、政治和文化。",
            "context": "这个世界有五种主要元素：火、水、土、风和以太。每种元素都有对应的种族和魔法体系。世界历史跨越了5000年，经历了三次大灾变。",
            "task_type": TaskType.WORLD_BUILDING,
            "expected_output_length": 5000,
            "creativity_required": True
        }
    ]
    
    # 运行测试
    for scenario in test_scenarios:
        print(f"\n--- 测试场景: {scenario['name']} ---")
        
        # 分析任务复杂度
        complexity = model_selector.analyze_task_complexity(
            prompt=scenario["prompt"],
            context=scenario["context"],
            task_type=scenario["task_type"],
            expected_output_length=scenario["expected_output_length"],
            creativity_required=scenario["creativity_required"]
        )
        
        print(f"任务复杂度: {complexity.value}")
        
        # 选择最佳模型
        model_id, _, selection_reason = model_selector.select_best_model(
            prompt=scenario["prompt"],
            context=scenario["context"],
            task_type=scenario["task_type"],
            expected_output_length=scenario["expected_output_length"],
            creativity_required=scenario["creativity_required"]
        )
        
        print(f"选择的模型: {model_id}")
        print(f"选择原因: {selection_reason['reason']}")
        print(f"匹配分数: {selection_reason.get('match_score', 'N/A')}")
        
        # 获取模型推荐
        recommendations = model_selector.get_model_recommendations(
            task_type=scenario["task_type"],
            complexity=complexity
        )
        
        print("\n推荐模型:")
        for i, rec in enumerate(recommendations[:3], 1):
            print(f"{i}. {rec['model_name']} (分数: {rec['score']})")
            print(f"   原因: {', '.join(rec['reasons'])}")
        
        # 解释模型选择
        explanation = model_selector.explain_model_choice(
            model_id=model_id,
            task_type=scenario["task_type"],
            complexity=complexity
        )
        
        print(f"\n选择解释: {explanation}")

if __name__ == "__main__":
    test_model_selector()