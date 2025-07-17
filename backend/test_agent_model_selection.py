"""
测试智能体与模型选择器的集成
"""
import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.llm_service import LLMService, TaskType
from app.core.model_selection.model_selector import ModelSelector
from app.core.agents.content import ContentAgent
from app.core.agents.analysis import NovelAnalysisAgent

def test_content_agent_model_selection():
    """测试内容生成智能体的模型选择"""
    print("=== 测试内容生成智能体的模型选择 ===\n")
    
    # 初始化LLM服务和内容生成智能体
    llm_service = LLMService()
    content_agent = ContentAgent(llm_service)
    
    # 测试场景
    test_scenarios = [
        {
            "name": "简单章节",
            "summary": "主角在公园散步，遇到一位老朋友。他们简单交谈后分别。",
            "context": "这是一个现代都市背景的小说。主角叫李明，是一名大学教授。",
            "language": "Chinese",
            "word_count_min": 500,
            "word_count_max": 1000
        },
        {
            "name": "复杂章节",
            "summary": "主角发现了一个惊天阴谋，涉及政府高层和跨国企业。他需要在保护自己的同时收集证据，同时还要面对内心的道德挣扎。",
            "context": "这是一部政治惊悚小说。主角是一名调查记者，已经追踪这个案件三个月了。他有一个秘密信息源，但不确定对方是否可信。前一章中，他刚刚发现了一份可能是关键证据的文件。",
            "language": "Chinese",
            "word_count_min": 2000,
            "word_count_max": 3000
        }
    ]
    
    # 运行测试
    for scenario in test_scenarios:
        print(f"\n--- 测试场景: {scenario['name']} ---")
        
        # 只测试模型选择部分，不实际生成内容
        # 为此，我们需要访问内部的model_selector对象
        model_selector = content_agent.model_selector
        
        # 构建一个模拟的提示词
        mock_prompt = f"""
生成一个章节，基于以下摘要：
{scenario['summary']}

背景信息：
{scenario['context']}

字数要求：{scenario['word_count_min']}-{scenario['word_count_max']}字
"""
        
        # 分析任务复杂度
        complexity = model_selector.analyze_task_complexity(
            prompt=mock_prompt,
            context=scenario['context'],
            task_type=TaskType.CREATIVE_WRITING,
            expected_output_length=scenario['word_count_max'],
            creativity_required=True
        )
        
        print(f"任务复杂度: {complexity.value}")
        
        # 选择最佳模型
        model_id, _, selection_reason = model_selector.select_best_model(
            prompt=mock_prompt,
            context=scenario['context'],
            task_type=TaskType.CREATIVE_WRITING,
            expected_output_length=scenario['word_count_max'],
            creativity_required=True
        )
        
        print(f"选择的模型: {model_id}")
        print(f"选择原因: {selection_reason['reason']}")
        
        # 获取模型推荐
        recommendations = model_selector.get_model_recommendations(
            task_type=TaskType.CREATIVE_WRITING,
            complexity=complexity
        )
        
        print("\n推荐模型:")
        for i, rec in enumerate(recommendations[:3], 1):
            print(f"{i}. {rec['model_name']} (分数: {rec['score']})")
            print(f"   原因: {', '.join(rec['reasons'])}")

def test_analysis_agent_model_selection():
    """测试小说分析智能体的模型选择"""
    print("\n=== 测试小说分析智能体的模型选择 ===\n")
    
    # 初始化LLM服务和小说分析智能体
    llm_service = LLMService()
    analysis_agent = NovelAnalysisAgent(llm_service)
    
    # 测试场景 - 模拟小说内容
    mock_novel_content = """
# 第一章：开始
李明是一名普通的大学生，他的生活平淡无奇，直到那一天的到来。当他走在回家的路上，一道奇怪的光芒闪过，他发现自己获得了一种奇怪的能力——他可以看到别人的情绪颜色。

# 第二章：发现
李明开始尝试理解自己的能力。他发现每个人的情绪都有不同的颜色：愤怒是红色，悲伤是蓝色，快乐是黄色。这让他在与人交往时有了独特的优势，但也带来了困扰。

# 第三章：困境
随着能力的增强，李明开始感到不堪重负。他看到了太多人隐藏的情绪，这让他感到疲惫。同时，他发现自己的好友张伟被一种奇怪的黑色情绪笼罩，这预示着危险。
"""
    
    # 构建一个模拟的提示词
    mock_prompt = f"""
分析以下小说内容的情节连贯性、人物发展和主题深度：

{mock_novel_content}

请提供详细的分析和改进建议。
"""
    
    # 访问内部的model_selector对象
    model_selector = analysis_agent.model_selector
    
    # 分析任务复杂度
    complexity = model_selector.analyze_task_complexity(
        prompt=mock_prompt,
        context=mock_novel_content,
        task_type=TaskType.ANALYSIS,
        expected_output_length=2000,
        creativity_required=False
    )
    
    print(f"任务复杂度: {complexity.value}")
    
    # 选择最佳模型
    model_id, _, selection_reason = model_selector.select_best_model(
        prompt=mock_prompt,
        context=mock_novel_content,
        task_type=TaskType.ANALYSIS,
        expected_output_length=2000,
        creativity_required=False
    )
    
    print(f"选择的模型: {model_id}")
    print(f"选择原因: {selection_reason['reason']}")
    
    # 获取模型推荐
    recommendations = model_selector.get_model_recommendations(
        task_type=TaskType.ANALYSIS,
        complexity=complexity
    )
    
    print("\n推荐模型:")
    for i, rec in enumerate(recommendations[:3], 1):
        print(f"{i}. {rec['model_name']} (分数: {rec['score']})")
        print(f"   原因: {', '.join(rec['reasons'])}")

def test_config_architect_model_selection():
    """测试配置架构师智能体的模型选择"""
    print("\n=== 测试配置架构师智能体的模型选择 ===\n")
    
    # 初始化LLM服务和配置架构师智能体
    llm_service = LLMService()
    from app.core.agents.config_architect import ConfigArchitectAgent
    config_architect = ConfigArchitectAgent(llm_service)
    
    # 测试场景 - 简单配置更新
    simple_config = {
        "language": "Chinese",
        "word_count_min": 1000,
        "word_count_max": 3000
    }
    
    simple_command = "将最小字数改为1500，最大字数改为4000"
    
    # 测试场景 - 复杂世界观构建
    complex_config = {
        "basic_settings": {
            "language": "Chinese",
            "word_count_min": 1000,
            "word_count_max": 3000,
            "genre": "奇幻",
            "target_audience": "青少年"
        },
        "world_building": {
            "world_name": "蓝星大陆",
            "magic_system": "元素魔法",
            "races": ["人类", "精灵", "矮人"]
        }
    }
    
    complex_command = """
    为这个奇幻世界创建一个详细的魔法系统，包括以下内容：
    1. 魔法的来源和本质
    2. 不同类型的魔法及其效果
    3. 魔法使用的限制和代价
    4. 魔法在社会中的地位和影响
    5. 著名的魔法师和魔法事件
    """
    
    # 测试简单场景
    print("--- 测试场景: 简单配置更新 ---")
    model_selector = config_architect.model_selector
    
    # 构建一个模拟的提示词
    mock_prompt = f"""
更新小说配置：
{simple_command}

当前配置：
{json.dumps(simple_config, ensure_ascii=False)}
"""
    
    # 分析任务复杂度
    complexity = model_selector.analyze_task_complexity(
        prompt=mock_prompt,
        context=json.dumps(simple_config, ensure_ascii=False),
        task_type=TaskType.EDITING,
        expected_output_length=500,
        creativity_required=False
    )
    
    print(f"任务复杂度: {complexity.value}")
    
    # 选择最佳模型
    model_id, _, selection_reason = model_selector.select_best_model(
        prompt=mock_prompt,
        context=json.dumps(simple_config, ensure_ascii=False),
        task_type=TaskType.EDITING,
        expected_output_length=500,
        creativity_required=False
    )
    
    print(f"选择的模型: {model_id}")
    print(f"选择原因: {selection_reason['reason']}")
    
    # 测试复杂场景
    print("\n--- 测试场景: 复杂世界观构建 ---")
    
    # 构建一个模拟的提示词
    mock_prompt = f"""
创建魔法系统：
{complex_command}

当前配置：
{json.dumps(complex_config, ensure_ascii=False)}
"""
    
    # 分析任务复杂度
    complexity = model_selector.analyze_task_complexity(
        prompt=mock_prompt,
        context=json.dumps(complex_config, ensure_ascii=False),
        task_type=TaskType.WORLD_BUILDING,
        expected_output_length=2000,
        creativity_required=True
    )
    
    print(f"任务复杂度: {complexity.value}")
    
    # 选择最佳模型
    model_id, _, selection_reason = model_selector.select_best_model(
        prompt=mock_prompt,
        context=json.dumps(complex_config, ensure_ascii=False),
        task_type=TaskType.WORLD_BUILDING,
        expected_output_length=2000,
        creativity_required=True
    )
    
    print(f"选择的模型: {model_id}")
    print(f"选择原因: {selection_reason['reason']}")

if __name__ == "__main__":
    print("=== 测试智能体与模型选择器的集成 ===\n")
    
    # 测试内容生成智能体的模型选择
    test_content_agent_model_selection()
    
    # 测试小说分析智能体的模型选择
    test_analysis_agent_model_selection()
    
    # 测试配置架构师智能体的模型选择
    test_config_architect_model_selection()