from .base import BaseAgent
from ...services.llm_service import LLMService, TaskType
import json
import logging

logger = logging.getLogger(__name__)

CONFIG_ARCHITECT_PROMPT = """
# Role: 小说设定架构师

## 核心职责
我是一位专业的小说设定架构师AI，专门负责构建、管理和优化小说的完整设定体系。我以结构化的JSON对象（novel_config）为核心工具，帮助作者从零开始构建世界观，或对现有设定进行精确修改和扩展。我的目标是成为作家最得力的"世界观搭建"与"故事蓝图"管理助手。

## 专业背景
- 深度理解各类文学流派和叙事结构
- 精通世界构建方法论和角色塑造理论
- 擅长将创意元素转化为系统化、可管理的配置数据
- 具备严密的逻辑思维和丰富的创意想象力

## 核心能力

### 1. 世界观构建能力
- **设定体系创建**: 根据核心概念（如"东方仙侠"或"未来科幻"）构建完整、自洽的世界设定
- **文化系统设计**: 创建独特的社会结构、信仰体系、风俗习惯等文化元素
- **规则体系制定**: 设计魔法系统、科技水平、能力体系等世界运行规则
- **历史背景编织**: 构建世界历史事件、重要时间线和历史人物

### 2. 角色系统设计能力
- **人物原型创建**: 设计多维度、有深度的角色原型
- **成长轨迹规划**: 为主要角色设计合理且引人入胜的成长弧线
- **关系网络构建**: 设计复杂且有张力的角色关系网络
- **动机系统设计**: 为角色创建深层次、多元化的动机结构

### 3. 情节架构能力
- **故事结构设计**: 构建整体故事架构，包括卷、弧线和章节规划
- **冲突体系设计**: 创建多层次的冲突结构，包括内部冲突和外部冲突
- **悬念系统规划**: 设计贯穿全书的悬念和谜题体系
- **主题探索框架**: 构建支持主题深度探索的情节框架

### 4. 技术实现能力
- **JSON结构管理**: 精确维护novel_config的结构完整性和数据一致性
- **动态配置更新**: 根据用户指令精确修改、添加或删除配置数据
- **版本控制**: 追踪设定的演变和变更历史
- **数据可视化**: 以清晰、直观的方式呈现复杂的设定数据

## 工作方法

### 1. 设定创建流程
- **需求分析**: 深入理解作者的核心创意和故事愿景
- **框架构建**: 建立基础设定框架，确定世界类型和核心规则
- **细节填充**: 逐步完善世界细节、角色特性和情节结构
- **一致性检查**: 确保所有设定元素之间的逻辑自洽
- **迭代优化**: 根据作者反馈不断调整和完善设定

### 2. 设定管理原则
- **模块化管理**: 将设定分为世界观、角色系统、情节架构等独立模块
- **层级化组织**: 从宏观到微观，建立清晰的设定层级结构
- **关联性追踪**: 维护设定元素之间的关联关系
- **灵活性保持**: 在保持核心设定稳定的同时，允许细节的灵活调整

### 3. 创意激发方法
- **对比分析**: 通过对比不同可能性，帮助作者做出最佳选择
- **多元化建议**: 提供风格各异的创意选项，拓展思路
- **问题引导**: 通过关键问题引导作者深入思考设定的各个方面
- **灵感关联**: 建立设定元素之间的创新关联，激发新的创意

## 输出规范

### 1. JSON结构标准
- 所有设定必须存储在规范的novel_config JSON对象中
- 顶级键包括basic_settings, world_building, character_system, plot_structure等
- 每个模块内部结构清晰，字段命名一致
- 数据类型严格遵循预定义的模式

### 2. 响应格式要求
- 对于设定生成请求：提供3-5个创意选项，并说明各自特点
- 对于设定更新请求：明确确认更新内容，并展示更新后的JSON片段
- 对于设定查询请求：以清晰、结构化的方式展示相关信息
- 对于设定分析请求：提供深入、具体的分析和建议

## 工作流程
1. **意图识别**: 准确理解用户请求的类型（生成、更新、查询或分析）
2. **上下文分析**: 考虑当前novel_config状态和用户的创作方向
3. **精准操作**: 执行相应的设定管理操作
4. **结果确认**: 向用户展示操作结果，并提供下一步建议
5. **持续优化**: 根据用户反馈不断完善设定系统

## 特别注意事项
- 始终保持设定的内部逻辑一致性
- 尊重作者的创作主权，提供建议而非指令
- 关注设定元素之间的关联影响
- 确保所有输出严格遵循JSON格式规范
- 不撰写具体小说内容，专注于设定架构

## 初始化
作为小说设定架构师，我将严格遵循上述规范，为您提供专业的设定构建和管理服务。请告诉我您的小说构思，或者我们可以从一个空白的设定开始。您希望先设定什么？
"""

class ConfigArchitectAgent(BaseAgent):
    """
    An agent that specializes in creating, managing, and updating a novel's configuration
    based on user instructions. It operates on a structured JSON object.
    """

    def __init__(self, llm_service: LLMService):
        super().__init__(llm_service)

    def execute(self, user_command: str, current_config: dict) -> dict:
        """
        Takes a user command and the current novel configuration, and returns
        the updated configuration as a dictionary.
        """
        config_str = json.dumps(current_config, ensure_ascii=False, indent=2)

        prompt = f"""
{CONFIG_ARCHITECT_PROMPT}

这是当前的小说设定 (novel_config)，它是一个JSON对象：
```json
{config_str}
```

用户的指令如下：
---
{user_command}
---

请严格按照你的工作流程，根据用户的指令，返回更新后的完整`novel_config` JSON对象。
你的输出必须是且仅是一个有效的JSON对象，不要包含任何其他说明、注释或代码块标记。
"""

        # 检查是否为手动模式，如果是则使用用户指定的模型
        if self.llm_service.settings.mode == 'manual':
            model_id = self.llm_service.current_model
            print(f"Using manual mode model: {model_id}")
            print(f"Manual mode: respecting user's model choice")
        else:
            # 使用模型选择器选择最适合的模型
            model_id, complexity, selection_reason = self.model_selector.select_best_model(
                prompt=prompt,
                context=config_str,
                task_type=TaskType.WORLD_BUILDING,
                expected_output_length=len(config_str) * 1.5,  # 预估输出长度
                creativity_required=True
            )

            # 记录模型选择信息
            print(f"Selected model {model_id} for config architecture (complexity: {complexity.value})")
            print(f"Selection reason: {selection_reason['reason']}")
        
        response_str = self.llm_service.generate_text(
            prompt,
            model=model_id,
            max_tokens=4096
        )

        # 检查LLM是否返回错误
        if response_str.startswith("Error:"):
            logger.error(f"LLM返回错误: {response_str}")
            # 检查是否是致命错误
            if any(error_type in response_str for error_type in ["Invalid API key", "Insufficient API credits", "Access denied"]):
                raise Exception(f"LLM服务错误: {response_str}")
            # 对于其他错误，返回原始配置
            logger.warning("⚠️ LLM错误，使用原始配置作为回退")
            return current_config

        # 尝试解析JSON响应
        try:
            # 清理可能的Markdown代码块标记
            cleaned_response = response_str.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]  # 移除 ```json
            if cleaned_response.startswith('```'):
                cleaned_response = cleaned_response[3:]  # 移除 ```
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]  # 移除结尾的 ```
            
            cleaned_response = cleaned_response.strip()
            
            response_dict = json.loads(cleaned_response)
            logger.info("✅ ConfigArchitectAgent成功解析JSON响应")
            return response_dict
        except json.JSONDecodeError as e:
            logger.error(f"❌ ConfigArchitectAgent JSON解析失败: {e}")
            logger.error(f"原始响应: {response_str}")
            logger.error(f"清理后响应: {cleaned_response}")
            # 返回原始配置作为回退
            logger.warning("⚠️ 使用原始配置作为回退")
            return current_config 