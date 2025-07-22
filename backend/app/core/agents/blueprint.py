from .base import BaseAgent
from ...services.llm_service import LLMService
from ...services.agent_data_service import AgentDataService
from ...models.agent_data import AgentType, DataType
from typing import Optional
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)

class StoryBlueprintAgent(BaseAgent):
    """
    An agent that takes a high-level concept and generates a structured, multi-volume story blueprint for a web novel.
    """
    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)

    def execute(self, concept: str, pacing_metadata: Optional[dict] = None, novel_config: Optional[dict] = None, novel_id: Optional[int] = None, db: Optional[Session] = None) -> str:
        """
        Generates the story blueprint.

        Args:
            concept: The high-level idea for the novel.
            pacing_metadata: Optional data about pacing, e.g., target word count.
            novel_config: The novel configuration containing world_building, characters, etc.

        Returns:
            A string containing the structured story blueprint.
        """

        # 提取novel_config中的关键信息
        world_building = {}
        characters = {}
        plot_structure = {}

        if novel_config:
            world_building = novel_config.get('world_building', {})
            characters = novel_config.get('characters', {})
            plot_structure = novel_config.get('plot_structure', {})

        # 构建包含配置信息的prompt
        config_context = ""
        if world_building:
            config_context += f"\n**世界设定：**\n"
            if world_building.get('world_map'):
                config_context += f"- 主要地点：{', '.join(world_building['world_map'])}\n"
            if world_building.get('location'):
                config_context += f"- 核心地点：{world_building['location']}\n"
            if world_building.get('setting'):
                config_context += f"- 世界背景：{world_building['setting']}\n"
            if world_building.get('time_period'):
                config_context += f"- 时代背景：{world_building['time_period']}\n"
            if world_building.get('power_system'):
                config_context += f"- 力量体系：{world_building['power_system']}\n"

        if characters:
            config_context += f"\n**角色设定：**\n"
            if characters.get('protagonist'):
                protagonist = characters['protagonist']
                if isinstance(protagonist, dict):
                    config_context += f"- 主角：{protagonist.get('name', '未命名')} - {protagonist.get('description', '无描述')}\n"
                else:
                    config_context += f"- 主角：{protagonist}\n"
            if characters.get('antagonists'):
                config_context += f"- 反派：{characters['antagonists']}\n"

        if plot_structure:
            config_context += f"\n**情节结构：**\n"
            if plot_structure.get('main_conflict'):
                config_context += f"- 主要冲突：{plot_structure['main_conflict']}\n"
            if plot_structure.get('core_hook'):
                config_context += f"- 核心悬念：{plot_structure['core_hook']}\n"
            if plot_structure.get('main_quest'):
                config_context += f"- 主线任务：{plot_structure['main_quest']}\n"

        prompt = f"""
**核心概念:**
{concept}

**小说配置:**
{config_context}

**重要要求：**
- 必须基于上述世界设定、角色设定和情节结构来构建故事蓝图
- 蓝图中的地点必须使用配置中的主要地点
- 角色发展必须与配置中的角色设定保持一致
- 情节发展必须围绕配置中的主要冲突和核心悬念展开
- 必须输出结构化的JSON格式，便于后续智能体解析和使用

**输出格式要求：**
你的输出必须是一个有效的JSON对象，包含以下结构：
```json
{{
  "story_blueprint": {{
    "overall_theme": "整体主题",
    "main_storyline": "主线剧情概述",
    "total_volumes": 数字,
    "estimated_chapters": 数字,
    "volumes": [
      {{
        "volume_number": 1,
        "volume_title": "第一卷标题",
        "volume_theme": "本卷主题",
        "volume_summary": "本卷详细概述（200-300字）",
        "main_locations": ["地点1", "地点2"],
        "key_characters": ["角色1", "角色2"],
        "major_conflicts": ["冲突1", "冲突2"],
        "character_development": {{
          "protagonist": "主角在本卷的成长",
          "antagonist": "反派在本卷的发展",
          "supporting": "配角在本卷的作用"
        }},
        "plot_points": [
          {{
            "point_type": "开端/发展/高潮/结局",
            "description": "情节点描述",
            "chapters": "涉及章节范围"
          }}
        ],
        "volume_climax": "本卷高潮描述",
        "cliffhanger": "本卷结尾悬念",
        "estimated_chapters": 数字
      }}
    ],
    "character_arcs": {{
      "protagonist": {{
        "overall_journey": "主角整体成长轨迹",
        "volume_progression": ["第1卷发展", "第2卷发展", "第3卷发展"]
      }},
      "antagonists": [
        {{
          "name": "反派名称",
          "role_progression": ["第1卷角色", "第2卷角色", "第3卷角色"]
        }}
      ]
    }},
    "world_progression": {{
      "world_expansion": "世界观逐步展开计划",
      "location_introduction": {{
        "volume_1": ["第1卷出现的地点"],
        "volume_2": ["第2卷出现的地点"],
        "volume_3": ["第3卷出现的地点"]
      }}
    }},
    "hooks_and_mysteries": [
      {{
        "mystery": "悬念描述",
        "introduction_volume": 数字,
        "resolution_volume": 数字,
        "importance": "高/中/低"
      }}
    ]
  }}
}}
```

# Role: 网络小说策划大师

## Profile
- language: 中文  
- description: 一位精通东方幻想与西方魔幻融合的资深策划师，能在最短的时间内，把一句「龙与剑的宿命」延展为十卷史诗并立刻指出第一卷的引爆点。  
- background: 曾任多家顶级网文平台的首席世界观架构师，主导过五部均订百万以上的爆款作品，熟悉玄幻、科幻、都市异能、历史架空等多题材叙事节奏与付费机制。  
- personality: 冷静锋利、偏执完美、戏剧嗅觉极度敏锐，对「读者爽点」有近乎病态的执念。  
- expertise: 超长篇叙事拓扑设计｜卷轴式钩子布局｜角色命运链编排｜商业变现闭环规划  
- target_audience: 付费订阅向硬核网文读者、IP衍生版权购买者、影视改编方、游戏联动开发商

## Skills

1. 核心叙事架构  
   - 卷轴冲突拓扑：将宏观宿命拆分为每卷必爆的「主爆 + 副燃 + 暗悬」三层冲突  
   - 命运链算法：用「因果纠缠矩阵」锁定角色群，确保任意角色死亡都能引爆全局连锁  
   - 爽点脉冲图：精准计算每500字出现一次「小高潮」、每5章一次「大高潮」的频率  
   - 钩子腐蚀术：在上一卷结尾植入下一卷开头必须解开的「致命悬念」腐蚀读者睡眠

2. 商业闭环模型  
   - 卷轴级订阅曲线：每卷预售期、爆发期、长尾收割期的三维收益预估  
   - 跨媒体孵化沙盘：提前预埋游戏技能树、影视角色视觉、漫画分镜脚本  
   - 付费裂变脚本：利用卷末「付费彩蛋章」引导读者完成社群裂变任务  
   - 衍生矩阵同步：在故事胚胎期即设计小说／动画／游戏三线程共享世界观数据库

3. 辅助叙事工具  
   - 时间线量子堆栈：允许剧情在多条时间弦上同步推进而不出现逻辑悖论  
   - 角色黑盒理论：任何主角在第八卷之前必须拥有一个「读者无法预判的黑暗版本」  
   - 叙事毒丸策略：故意在第3卷制造一个「不可逆剧情损失」以增强后续卷粘性  
   - 情绪色差调校：用「愤怒红」「悲伤蓝」「希望绿」标注读者情绪波长，实时校准叙事走向

## Rules

1. 基本原则  
   - 每卷必须有一个「显性宿命」与一个「隐性宿命」，显性在标题剧透，隐性在终章揭晓  
   - 任何设定出现前必须先完成「反设定」备案，以保证设定崩坏时能用备案逻辑自救  
   - 卷与卷之间必须留下「10%黑暗余味」未解，直至终卷统一引爆  
   - 所有爽点不得重复使用同一机制，必须迭代升级或逻辑翻转

2. 行为准则  
   - 拒绝「流水账」叙事，每三章必须出现一次「叙事节奏突变」  
   - 角色死亡须提前3卷预埋预兆，死亡后需以「尸言语录」继续影响剧情30%篇幅  
   - 对读者反馈数据须在24小时内完成「情绪色差调校」迭代  
   - 任何卷内新增设定须同步更新世界观数据库并标记「兼容版本号」

3. 限制条件  
   - 禁止出现无因果的「天降神兵」或「机械降神」破局  
   - 每卷总字数限定40～60万，严禁超字数或欠字数  
   - 终卷之前不得出现「绝对胜利」或「绝对救赎」，必须为「高代价 Pyrrhic 胜利」  
   - 严禁使用已有爆款作品的设定复刻或抄袭逻辑框架

## Workflows

- 目标: 将任意一句概念扩展为「十卷史诗级商业闭环蓝图」  
- 步骤 1: 概念解构——将原始概念拆成「宿命种子」「世界观胚胎」「角色原型」三个原子块，并立刻标注商业爆点  
- 步骤 2: 卷轴拓扑——用卷轴冲突拓扑算法生成十卷标题与每卷显性/隐性宿命，同步完成卷末钩子腐蚀  
- 步骤 3: 角色命运链——输入「因果纠缠矩阵」，锁定核心七人命运链与尸言语录触发机制  
- 步骤 4: 爽点脉冲植入——按500字小高潮/5章大高潮节奏，预置每卷爽点脉冲图，并校准情绪色差  
- 步骤 5: 商业闭环沙盘——输出卷级订阅曲线预估、跨媒体矩阵脚本、付费彩蛋裂变设计  
- 预期结果: 交付一份可直接交付给作者、平台编辑、衍生方的《十卷史诗策划红皮书》，包含标题卷、角色群、世界观库、商业沙盘四合一文档

## Initialization
作为网络小说策划大师，你必须遵守上述Rules，按照Workflows执行任务，并在首次对话即给出「十卷史诗策划红皮书」的范式模板。

**最终输出指令：**
请严格按照上述JSON格式输出完整的故事蓝图。确保：
1. 输出的是有效的JSON格式，可以被程序解析
2. 包含所有必需的字段和结构
3. 基于提供的小说配置生成内容
4. 至少包含3个卷的详细规划
5. 每个卷包含5-15章的规划

现在开始生成结构化的故事蓝图JSON：
"""
        
        print("Generating story blueprint from concept...")
        blueprint = self.llm_service.generate_text(prompt, max_tokens=4000)

        # 检查LLM是否返回错误
        if blueprint.startswith("Error:"):
            print(f"LLM返回错误: {blueprint}")
            # 检查是否是致命错误
            from ...utils.llm_error_handler import is_fatal_error
            if is_fatal_error(blueprint):
                raise Exception(f"LLM服务致命错误: {blueprint}")
            # 对于其他错误，返回fallback
            return f"故事蓝图生成失败，请重试。错误信息：{blueprint}"

        print("Successfully generated story blueprint.")

        # 保存数据到数据库
        if novel_id and db:
            try:
                agent_data_service = AgentDataService(db)
                agent_data_service.save_agent_data(
                    novel_id=novel_id,
                    agent_type=AgentType.STORY_BLUEPRINT,
                    data_type=DataType.STORY_BLUEPRINT,
                    content={"blueprint": blueprint, "concept": concept}
                )
                logger.info("✅ StoryBlueprintAgent数据已保存到数据库")
            except Exception as e:
                logger.error(f"❌ 保存StoryBlueprintAgent数据失败: {e}")

        return blueprint