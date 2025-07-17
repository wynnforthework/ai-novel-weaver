"""
测试模型选择系统在集成小说创作流程中的表现
"""
import os
import sys
import json
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.llm_service import LLMService, TaskType
from app.core.model_selection.model_selector import ModelSelector, ComplexityLevel
from app.core.model_selection.visualization import ModelSelectionVisualizer
from app.core.model_selection.dashboard import ModelSelectionDashboard
from app.core.agents.content import ContentAgent
from app.core.agents.analysis import NovelAnalysisAgent
from app.core.agents.config_architect import ConfigArchitectAgent
from app.core.orchestrator.agent_coordinator import AgentCoordinator
from app.core.memory.memory_manager import MemoryManager

def test_integrated_novel_creation():
    """测试模型选择系统在小说创作流程中的集成表现"""
    print("=== 测试模型选择系统在小说创作流程中的集成表现 ===\n")
    
    # 初始化LLM服务和相关组件
    llm_service = LLMService()
    model_selector = ModelSelector(llm_service)
    visualizer = ModelSelectionVisualizer(model_selector)
    dashboard = ModelSelectionDashboard(llm_service, novel_id=888)  # 使用测试用的novel_id
    
    # 初始化智能体
    content_agent = ContentAgent(llm_service)
    analysis_agent = NovelAnalysisAgent(llm_service)
    config_architect = ConfigArchitectAgent(llm_service)
    
    # 确保可视化目录存在
    os.makedirs("backend/visualizations/integrated_test", exist_ok=True)
    
    print("模拟小说创作流程...")
    
    # 步骤1: 创建小说概念和配置
    print("\n--- 步骤1: 创建小说概念和配置 ---")
    concept = "一个年轻人发现自己拥有了穿越不同平行世界的能力，但每次穿越都会带来意想不到的后果。"
    initial_config = {
        "language": "Chinese",
        "target_word_count": 500000,
        "chapters_per_arc": 5,
        "word_count_min": 1000,
        "word_count_max": 3000
    }
    
    # 记录模型选择
    config_prompt = f"为以下概念创建小说配置：{concept}"
    
    # 使用模型选择器选择最佳模型
    model_id, complexity, selection_reason = model_selector.select_best_model(
        prompt=config_prompt,
        context="",
        task_type=TaskType.WORLD_BUILDING,
        expected_output_length=2000,
        creativity_required=True
    )
    
    print(f"为配置创建选择的模型: {model_id}")
    print(f"任务复杂度: {complexity.value}")
    print(f"选择原因: {selection_reason['reason']}")
    
    # 记录到仪表板
    dashboard.record_model_selection(
        task_type=TaskType.WORLD_BUILDING,
        prompt=config_prompt,
        context="",
        selected_model=model_id,
        complexity=complexity,
        selection_reason=selection_reason,
        task_name="小说配置创建"
    )
    
    # 可视化任务复杂度分析
    complexity_chart = visualizer.visualize_complexity_analysis(
        prompt=config_prompt,
        context="",
        task_type=TaskType.WORLD_BUILDING,
        expected_output_length=2000,
        creativity_required=True,
        save_path="backend/visualizations/integrated_test/config_complexity.png"
    )
    
    print(f"配置任务复杂度分析图表: {complexity_chart}")
    
    # 步骤2: 创建世界设定
    print("\n--- 步骤2: 创建世界设定 ---")
    world_building_prompt = f"""
为以下概念创建详细的世界设定：

{concept}

请包括以下内容：
1. 平行世界的基本规则
2. 穿越能力的工作原理和限制
3. 主要平行世界的描述
4. 穿越带来的后果类型
"""
    
    # 使用模型选择器选择最佳模型
    model_id, complexity, selection_reason = model_selector.select_best_model(
        prompt=world_building_prompt,
        context=concept,
        task_type=TaskType.WORLD_BUILDING,
        expected_output_length=3000,
        creativity_required=True
    )
    
    print(f"为世界设定选择的模型: {model_id}")
    print(f"任务复杂度: {complexity.value}")
    print(f"选择原因: {selection_reason['reason']}")
    
    # 记录到仪表板
    dashboard.record_model_selection(
        task_type=TaskType.WORLD_BUILDING,
        prompt=world_building_prompt,
        context=concept,
        selected_model=model_id,
        complexity=complexity,
        selection_reason=selection_reason,
        task_name="世界设定创建"
    )
    
    # 可视化任务复杂度分析
    complexity_chart = visualizer.visualize_complexity_analysis(
        prompt=world_building_prompt,
        context=concept,
        task_type=TaskType.WORLD_BUILDING,
        expected_output_length=3000,
        creativity_required=True,
        save_path="backend/visualizations/integrated_test/world_building_complexity.png"
    )
    
    print(f"世界设定任务复杂度分析图表: {complexity_chart}")
    
    # 步骤3: 创建角色设定
    print("\n--- 步骤3: 创建角色设定 ---")
    character_prompt = f"""
为以下概念创建主要角色设定：

{concept}

请包括以下内容：
1. 主角的背景、性格和动机
2. 主角的穿越能力如何被发现和发展
3. 主要配角及其与主角的关系
4. 主要反派角色及其目标
"""
    
    # 使用模型选择器选择最佳模型
    model_id, complexity, selection_reason = model_selector.select_best_model(
        prompt=character_prompt,
        context=concept,
        task_type=TaskType.CHARACTER_DEVELOPMENT,
        expected_output_length=2500,
        creativity_required=True
    )
    
    print(f"为角色设定选择的模型: {model_id}")
    print(f"任务复杂度: {complexity.value}")
    print(f"选择原因: {selection_reason['reason']}")
    
    # 记录到仪表板
    dashboard.record_model_selection(
        task_type=TaskType.CHARACTER_DEVELOPMENT,
        prompt=character_prompt,
        context=concept,
        selected_model=model_id,
        complexity=complexity,
        selection_reason=selection_reason,
        task_name="角色设定创建"
    )
    
    # 可视化任务复杂度分析
    complexity_chart = visualizer.visualize_complexity_analysis(
        prompt=character_prompt,
        context=concept,
        task_type=TaskType.CHARACTER_DEVELOPMENT,
        expected_output_length=2500,
        creativity_required=True,
        save_path="backend/visualizations/integrated_test/character_complexity.png"
    )
    
    print(f"角色设定任务复杂度分析图表: {complexity_chart}")
    
    # 步骤4: 创建情节大纲
    print("\n--- 步骤4: 创建情节大纲 ---")
    plot_prompt = f"""
为以下概念创建情节大纲：

{concept}

请包括以下内容：
1. 三幕结构的故事架构
2. 主要转折点和高潮
3. 主角的成长弧线
4. 主要冲突和解决方案
"""
    
    # 使用模型选择器选择最佳模型
    model_id, complexity, selection_reason = model_selector.select_best_model(
        prompt=plot_prompt,
        context=concept,
        task_type=TaskType.PLOT_DEVELOPMENT,
        expected_output_length=3000,
        creativity_required=True
    )
    
    print(f"为情节大纲选择的模型: {model_id}")
    print(f"任务复杂度: {complexity.value}")
    print(f"选择原因: {selection_reason['reason']}")
    
    # 记录到仪表板
    dashboard.record_model_selection(
        task_type=TaskType.PLOT_DEVELOPMENT,
        prompt=plot_prompt,
        context=concept,
        selected_model=model_id,
        complexity=complexity,
        selection_reason=selection_reason,
        task_name="情节大纲创建"
    )
    
    # 可视化任务复杂度分析
    complexity_chart = visualizer.visualize_complexity_analysis(
        prompt=plot_prompt,
        context=concept,
        task_type=TaskType.PLOT_DEVELOPMENT,
        expected_output_length=3000,
        creativity_required=True,
        save_path="backend/visualizations/integrated_test/plot_complexity.png"
    )
    
    print(f"情节大纲任务复杂度分析图表: {complexity_chart}")
    
    # 步骤5: 创建第一章内容
    print("\n--- 步骤5: 创建第一章内容 ---")
    chapter_context = """
主角李明是一名普通大学生，某天晚上他做了一个奇怪的梦，梦见自己站在一个巨大的门户前，门户另一边是一个与现实世界相似但又有些不同的世界。
醒来后，他发现自己的手腕上出现了一个奇怪的符号，当他触摸这个符号时，他感到一阵眩晕，周围的景象开始扭曲...
"""
    
    chapter_prompt = f"""
创作小说的第一章，介绍主角和他发现自己穿越能力的过程。

章节要点：
1. 介绍主角李明的日常生活
2. 描述他第一次意外穿越的经历
3. 他对自己新能力的困惑和恐惧
4. 章节以他决定尝试控制这种能力结束
"""
    
    # 使用内容智能体的模型选择器选择最佳模型
    model_id, complexity, selection_reason = content_agent.model_selector.select_best_model(
        prompt=chapter_prompt,
        context=chapter_context,
        task_type=TaskType.CREATIVE_WRITING,
        expected_output_length=3000,
        creativity_required=True
    )
    
    print(f"为第一章内容选择的模型: {model_id}")
    print(f"任务复杂度: {complexity.value}")
    print(f"选择原因: {selection_reason['reason']}")
    
    # 记录到仪表板
    dashboard.record_model_selection(
        task_type=TaskType.CREATIVE_WRITING,
        prompt=chapter_prompt,
        context=chapter_context,
        selected_model=model_id,
        complexity=complexity,
        selection_reason=selection_reason,
        chapter_id=1,
        task_name="第一章创作"
    )
    
    # 可视化任务复杂度分析
    complexity_chart = visualizer.visualize_complexity_analysis(
        prompt=chapter_prompt,
        context=chapter_context,
        task_type=TaskType.CREATIVE_WRITING,
        expected_output_length=3000,
        creativity_required=True,
        save_path="backend/visualizations/integrated_test/chapter1_complexity.png"
    )
    
    print(f"第一章内容任务复杂度分析图表: {complexity_chart}")
    
    # 步骤6: 分析第一章质量
    print("\n--- 步骤6: 分析第一章质量 ---")
    chapter_content = """
第一章：异常的符号

李明揉了揉惺忪的睡眼，闹钟显示早上七点半。阳光透过半开的窗帘洒进来，在他凌乱的书桌上投下斑驳的光影。作为一名大三的物理系学生，他的桌上堆满了各种教材和笔记，还有几本关于平行宇宙理论的课外读物。

"又是一个普通的周一，"李明自言自语道，伸了个懒腰。然而，当他低头看向自己的左手腕时，他愣住了。

一个奇怪的符号出现在他的手腕内侧，看起来像是某种古老文字与现代几何图形的结合体。它呈现出淡淡的蓝色光芒，似乎在他的皮肤下若隐若现。

"这是什么？"李明困惑地用右手食指轻轻触碰那个符号。

就在他的指尖接触到符号的瞬间，一阵强烈的眩晕感袭来。他的视野开始扭曲，周围的景象如同水中倒影般波动起来。李明感到一阵失重感，仿佛被某种无形的力量拉扯着。

当眩晕感消退时，李明发现自己站在一个完全陌生的地方。这里看起来也是一个大学校园，但建筑风格截然不同，呈现出一种未来主义的设计。学生们穿着统一的深蓝色制服，手腕上都戴着某种发光的装置。天空中，几架形状奇特的飞行器低空掠过。

"这...这是哪里？"李明惊恐地环顾四周，没有人注意到他的突然出现，仿佛他本就属于这里。

一块巨大的全息显示屏悬浮在中央广场上方，显示着日期：2023年4月15日。与他所在的世界是同一天，但显然，这是一个科技更为发达的平行世界。

李明的心跳加速，他下意识地再次触摸手腕上的符号。同样的眩晕感再次袭来，当他恢复意识时，他已经回到了自己的宿舍。

他大口喘着气，冷汗浸湿了后背。刚才发生的一切如此真实，不像是幻觉或梦境。李明急忙查看手机上的时间——他只离开了不到一分钟。

接下来的几天，李明反复尝试触发这种奇怪的能力。他发现每次触碰那个符号，他都会被传送到不同的平行世界。有些世界与他的现实几乎相同，只有微小的差异；有些则截然不同，科技水平、社会结构甚至自然法则都与他所知的世界相去甚远。

更令人不安的是，他注意到每次穿越后，他的现实世界都会发生一些微妙的变化。一开始只是一些无关紧要的小事——他确信自己的笔记本电脑曾经是黑色的，现在却变成了深蓝色；他最喜欢的咖啡馆突然多了一个他从未注意过的角落书架。

但随着穿越次数的增加，这些变化开始变得更加明显。他的室友王浩突然提起一个李明从未听说过的共同经历；他的物理学教授在讲述一个与李明记忆中完全不同的科学发现历史。

李明意识到，每次穿越都会对现实造成某种程度的扭曲。他既害怕又好奇，不知道这种能力的来源和目的。但有一点他很确定——他需要学会控制这种能力，否则，他可能会永远迷失在无数平行世界的迷宫中。

坐在宿舍的床上，李明深吸一口气，再次将手指放在手腕的符号上。这一次，他不会只是随机穿越。他要尝试有意识地引导自己前往特定的世界，探索这种能力的极限，以及它对现实的影响。

"无论这种能力从何而来，"李明喃喃自语，"我都要弄清楚它的真相。"

随着他的手指接触符号，熟悉的眩晕感再次袭来，周围的世界开始扭曲变形...
"""
    
    analysis_prompt = f"""
分析以下小说章节的质量，包括情节连贯性、人物塑造和主题表达：

{chapter_content}

请提供详细的分析和改进建议。
"""
    
    # 使用分析智能体的模型选择器选择最佳模型
    model_id, complexity, selection_reason = analysis_agent.model_selector.select_best_model(
        prompt=analysis_prompt,
        context=chapter_content,
        task_type=TaskType.ANALYSIS,
        expected_output_length=2000,
        creativity_required=False
    )
    
    print(f"为章节分析选择的模型: {model_id}")
    print(f"任务复杂度: {complexity.value}")
    print(f"选择原因: {selection_reason['reason']}")
    
    # 记录到仪表板
    dashboard.record_model_selection(
        task_type=TaskType.ANALYSIS,
        prompt=analysis_prompt,
        context=chapter_content,
        selected_model=model_id,
        complexity=complexity,
        selection_reason=selection_reason,
        chapter_id=1,
        task_name="第一章分析"
    )
    
    # 可视化任务复杂度分析
    complexity_chart = visualizer.visualize_complexity_analysis(
        prompt=analysis_prompt,
        context=chapter_content,
        task_type=TaskType.ANALYSIS,
        expected_output_length=2000,
        creativity_required=False,
        save_path="backend/visualizations/integrated_test/analysis_complexity.png"
    )
    
    print(f"章节分析任务复杂度分析图表: {complexity_chart}")
    
    # 生成仪表板
    print("\n--- 生成模型选择仪表板 ---")
    dashboard_files = dashboard.generate_dashboard()
    
    print("仪表板已生成，包含以下文件:")
    for name, path in dashboard_files.items():
        print(f"- {name}: {path}")
    
    print(f"\n仪表板HTML文件: {dashboard_files['dashboard_html']}")
    print(f"请在浏览器中打开此文件查看完整仪表板")
    
    # 分析模型选择模式
    print("\n--- 分析模型选择模式 ---")
    patterns = dashboard.analyze_model_selection_patterns()
    
    print("\n模型选择模式分析结果:")
    
    # 打印每种任务类型最常用的模型
    print("\n每种任务类型最常用的模型:")
    for task_type, data in patterns["most_used_models_by_task"].items():
        print(f"- {task_type}: {data['model']} ({data['count']}次, {data['percentage']:.1f}%)")
    
    # 获取模型调整建议
    print("\n--- 获取模型调整建议 ---")
    recommendations = dashboard.recommend_model_adjustments()
    
    print("\n模型调整建议:")
    if "recommendations" in recommendations and recommendations["recommendations"]:
        for i, rec in enumerate(recommendations["recommendations"], 1):
            print(f"\n建议 {i} (优先级: {rec['priority']}):")
            print(f"- 类型: {rec['type']}")
            print(f"- 建议: {rec['recommendation']}")
    else:
        print("没有找到需要调整的地方，当前模型选择已经很好")

def test_with_agent_coordinator():
    """测试模型选择系统与智能体协调器的集成"""
    print("\n=== 测试模型选择系统与智能体协调器的集成 ===\n")
    
    # 初始化LLM服务和智能体协调器
    llm_service = LLMService()
    coordinator = AgentCoordinator(llm_service, novel_id=777)  # 使用测试用的novel_id
    dashboard = ModelSelectionDashboard(llm_service, novel_id=777)
    
    # 确保可视化目录存在
    os.makedirs("backend/visualizations/coordinator_test", exist_ok=True)
    
    # 测试初始化小说
    print("测试初始化小说...")
    concept = "一个年轻人发现自己拥有了穿越不同平行世界的能力，但每次穿越都会带来意想不到的后果。"
    initial_config = {
        "language": "Chinese",
        "target_word_count": 500000,
        "chapters_per_arc": 5,
        "word_count_min": 1000,
        "word_count_max": 3000
    }
    
    # 使用协调器初始化小说
    print("\n--- 使用协调器初始化小说 ---")
    init_result = coordinator.initialize_novel(concept, initial_config)
    
    print(f"初始化状态: {init_result['status']}")
    print(f"蓝图长度: {len(init_result['blueprint'])} 字符")
    
    # 检查协调器中的各个智能体是否有模型选择器
    print("\n--- 检查协调器中的智能体模型选择器 ---")
    agents = [
        ("blueprint_agent", coordinator.blueprint_agent),
        ("arc_agent", coordinator.arc_agent),
        ("summary_agent", coordinator.summary_agent),
        ("content_agent", coordinator.content_agent),
        ("world_state_agent", coordinator.world_state_agent),
        ("character_agent", coordinator.character_agent),
        ("analysis_agent", coordinator.analysis_agent),
        ("planning_agent", coordinator.planning_agent),
        ("improve_agent", coordinator.improve_agent),
        ("config_architect", coordinator.config_architect),
        ("config_updater", coordinator.config_updater)
    ]
    
    for agent_name, agent in agents:
        has_model_selector = hasattr(agent, "model_selector")
        print(f"{agent_name}: {'✓' if has_model_selector else '✗'} 模型选择器")
    
    # 创建模拟Arc对象用于协调器
    mock_arc = type('obj', (object,), {
        'id': 1,
        'title': '第一个情节弧线'
    })
    
    # 使用协调器创建章节
    print("\n--- 使用协调器创建章节 ---")
    chapter_data = coordinator.create_chapter(mock_arc, "Chinese", 1000, 3000)
    
    print(f"章节标题: {chapter_data.get('title', 'N/A')}")
    print(f"章节摘要: {chapter_data.get('summary', 'N/A')[:100]}...")
    print(f"章节内容长度: {len(chapter_data.get('content', ''))} 字符")
    
    # 创建模拟Chapter对象用于分析
    mock_chapter = type('obj', (object,), {
        'id': 1,
        'title': chapter_data.get("title", "第1章"),
        'content': chapter_data.get("content", ""),
        'summary': chapter_data.get("summary", "")
    })
    
    # 使用协调器分析章节
    print("\n--- 使用协调器分析章节 ---")
    analysis = coordinator.analyze_chapter(mock_chapter)
    
    print(f"世界状态更新: {len(analysis.get('world_state_updates', {}))} 项")
    print(f"角色更新: {len(analysis.get('character_updates', {}))} 项")
    
    # 生成仪表板
    print("\n--- 生成模型选择仪表板 ---")
    dashboard_files = dashboard.generate_dashboard()
    
    print("仪表板已生成，包含以下文件:")
    for name, path in dashboard_files.items():
        print(f"- {name}: {path}")

if __name__ == "__main__":
    print("=== 测试模型选择系统在集成小说创作流程中的表现 ===\n")
    
    # 测试集成小说创作流程
    test_integrated_novel_creation()
    
    # 测试与智能体协调器的集成
    test_with_agent_coordinator()
    
    print("\n所有测试完成，结果已保存到 backend/visualizations/ 目录")
