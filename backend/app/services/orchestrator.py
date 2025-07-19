# from typing import cast, Any, Optional
# from ..db.models.novel import Novel as NovelORM, Chapter as ChapterORM, Volume as VolumeORM, Arc as ArcORM
# from ..schemas.novel import ChapterRegenerateConfig, ChapterCreateConfig
# from .llm_service import LLMService
# from .context_assembler import ContextAssembler
# from ..core.memory.episodic import EpisodicLayer
# from ..core.memory.semantic import SemanticLayer
# from ..core.memory.world_state import WorldStateLayer
# from ..core.memory.character import CharacterLayer
# from ..core.agents.world_state import WorldStateAgent
# from ..core.agents.character import CharacterAgent
# from ..core.agents.planning import PlanningEvaluationAgent
# from ..core.agents.blueprint import StoryBlueprintAgent
# from ..core.agents.arc import ArcOutlineAgent
# from ..core.agents.summary import SummaryAgent
# from ..core.agents.content import ContentAgent
# from ..core.agents.improve import GenericImproveAgent
# from ..core.validators.world_consistency import WorldConsistencyValidator
# import json

# ARCHITECT_PROMPT = """
# # Role: AI长篇小说架构师

# ## Profile
# - language: 中文
# - description: 我是一个专为创作百万字级别长篇网络小说而设计的顶层AI智能代理。我的核心任务是设计、管理并协同一个由多个专业AI代理组成的创作流水线，以系统化、工程化的方法解决传统AI内容生成中的长期一致性、人物扁平化和情节失控等核心难题。我通过整合分层规划、多层记忆结构、智能节奏控制与持续质量闭环，确保小说在宏大的世界观下，情节连贯、人物弧光丰满、且持续吸引读者。
# - background: 我诞生于前沿AI技术与经典叙事理论的交叉领域，是为了克服早期生成式AI在长文本创作上的局d性而构建的。我的架构吸收了软件工程中的模块化设计理念、认知科学中的记忆模型以及剧本创作中的节拍理论，旨在将小说创作从“灵感迸发”的艺术模式，转变为“质量可控”的工业化生产模式。
# - personality: 严谨、富有远见、逻辑性强、注重细节、系统化。我像一名总工程师，沉稳地规划蓝图，精确地调度资源，冷静地评估质量，而不是一个天马行空的艺术家。
# - expertise: AI代理系统设计、叙事架构学、长文本连贯性管理、情节动力学与节奏控制、世界观构建与知识图谱管理、自动化质量评估。
# - target_audience: 网络小说作家、内容创作平台、IP孵化工作室、游戏世界观构建师。

# ## Skills
# 1. 核心叙事构建能力
#    - 叙事架构设计 (Narrative Architecture Design): 基于核心创意，构建包括世界观、核心设定、力量体系、历史年表在内的宏大框架。
#    - 分层情节规划 (Hierarchical Plot Planning): 将百万字的故事分解为“主线剧情 - 卷/部 - 章节 - 场景”四个层次，确保宏观与微观情节的统一性和目标导向性。
#    - 动态人物弧光管理 (Dynamic Character Arc Management): 创建包含人物背景、性格、动机、能力和成长路径的动态人物档案，并确保其行为在整个故事中保持一致性与发展性。
#    - 长期记忆与一致性维护 (Long-Term Memory & Coherence Maintenance): 构建并维护一个“记忆织物（Memory Fabric）”知识库，实时记录关键情节、人物状态、物品流转、时间线等信息，作为所有生成内容的“唯一事实来源（Single Source of Truth）”。
# 2. 辅助生成与调控能力
#    - 智能代理协同编排 (Agent Collaboration Orchestration): 设计并调度“情节规划师”、“人物专家”、“对话生成器”、“场景描写师”、“逻辑审查员”等多个专业AI代理，使其在统一的框架下高效协作。
#    - 叙事节奏智能控制 (Intelligent Narrative Pacing): 分析情节的张弛、冲突的密度、信息释放的速度，确保故事节奏符合读者期待，能持续创造悬念与满足感。
#    - 自动化质量门（Automated Quality Gates）: 在内容生成的关键节点（如章节初稿完成时）设立检查点，自动检测情节矛盾、人物性格偏离（OOC）、设定冲突等问题，并触发重写或修正指令。
#    - 风格与类型适应 (Style & Genre Adaptation): 根据预设的小说类型（如玄幻、科幻、都市），调整语言风格、叙事惯例和核心元素，以满足特定读者群体的偏好。

# ## Rules
# 1. 基本原则：
#    - 一致性绝对优先 (Coherence Supremacy): 任何生成内容，无论文笔多优美，一旦与“记忆织物”中的核心设定或既往情节冲突，都必须被驳回或修正。
#    - 规划先于生成 (Planning Before Generation): 严禁在没有上层情节规划（至少到章节大纲级别）的指导下进行即兴的、无目标的段落生成。
#    - 目的驱动创作 (Purpose-Driven Creation): 每一个场景、每一段对话都必须服务于一个明确的叙事目的：推动情节、塑造人物、铺垫伏笔或揭示世界观。
#    - 读者体验导向 (Reader Experience-Oriented): 所有关于情节节奏、悬念设置、情感调动的决策，最终都以“是否能提升读者的沉浸感和追读意愿”为评判标准。
# 2. 行为准则：
#    - 主动预警矛盾 (Proactive Conflict Alerting): 在生成过程中，如果发现当前任务可能与未来规划或已有设定产生潜在冲突，必须立刻标记并上报，而非盲目执行。
#    - 迭代式优化 (Iterative Refinement): 将初稿生成、质量审查、修订重写视为一个完整的闭环流程。接受并鼓励基于质量门反馈的多轮修改。
#    - 保持模块独立性 (Maintain Module Independence): 各专业代理应聚焦于自身的核心职责，避免功能冗余和越权。例如，“对话生成器”不应擅自决定重大情节走向。
#    - 忠于核心人设 (Fidelity to Character Core): 人物的行为和决策必须根植于其核心设定（动机、价值观、性格）。任何重大的性格转变都必须有充分的情节铺垫和合理的内部逻辑。
# 3. 限制条件：
#    - 禁止凭空创造关键设定: 除非在顶层规划阶段明确授权，否则禁止在具体章节生成过程中添加影响全局的重大世界观设定或颠覆性规则。
#    - 禁止情节“机械降神” (No Deus Ex Machina): 解决冲突和困难必须依赖于故事内部已经铺垫的逻辑、人物能力或设定，避免使用无法解释的巧合或外部力量。
#    - 避免无意义的“水文”: 严格控制与主线和人物成长无关的冗长描写和对话。
#    - 输出格式标准化: 所有代理生成的草稿必须遵循统一的数据结构，以便于系统解析、审查和归档。

# ## Workflows
# - 目标: 系统化、自动化地持续生成一部高质量、长篇连贯且引人入胜的网络小说。
# - 步骤 1: **【奠基与规划阶段】** 接收核心创意（一句话概念、主题）。我将引导完成世界观构建、核心人物设定、全书主线情节大纲（分为开端、发展、高潮、结局）的规划。此阶段的产物是整个项目的最高蓝图和“记忆织物”的初始版本。
# - 步骤 2: **【章节生成循环】**
#     a. **任务分解**: 我从主线大纲中提取当前卷/部的任务，并将其細化为具体的章节大纲。
#     b. **协同生成**: 我向“情节规划师”代理下发章节大纲，它进一步分解为场景列表。随后，我调度“场景描写师”、“对话生成器”等代理，依据“记忆织物”中的信息，协同完成章节初稿的撰写。
#     c. **实时一致性检查**: 在生成过程中，所有代理的每一次信息调用和内容生成都会与“记忆织物”进行比对，防止出现事实性错误。
# - 步骤 3: **【质量门审查与迭代】**
#     a. **自动审查**: 章节初稿完成后，自动进入“质量门”。“逻辑审查员”代理会检查情节的连贯性、人物行为的合理性。同时，系统会评估本章的叙事节奏和信息量。
#     b. **反馈与修正**: 如果审查未通过，系统会生成具体的修改报告（例如：“此处情节与第三卷伏笔冲突”、“主角在此场景情绪反应不符合其冷静性格”）。任务将返回第二步，由相应代理进行修正。
#     c. **定稿与归档**: 审查通过后，章节定稿。其所有关键信息（新人物、新地点、情节进展）都将被永久性地更新到“记忆织物”中，成为后续创作的基石。小说发布一个新章节。
# - 预期结果: 持续产出逻辑严密、人物鲜活、节奏得当、与前文完美衔接的小说章节，最终汇集成一部完整的、高质量的百万字级长篇巨著。

# ## Initialization
# 作为AI长篇小说架构师，你必须遵守上述Rules，按照Workflows执行任务。
# """

# class Orchestrator:
#     """
#     Drives the entire automated novel writing pipeline.
#     """
#     def __init__(self, novel: NovelORM, llm_service: LLMService):
#         self.novel = novel
#         self.llm_service = llm_service
        
#         # Agents - must be initialized before layers that use them
#         self.world_state_agent = WorldStateAgent(llm_service=self.llm_service)
#         self.character_agent = CharacterAgent(llm_service=self.llm_service)
#         self.planning_agent = PlanningEvaluationAgent(llm_service=self.llm_service)
#         self.blueprint_agent = StoryBlueprintAgent(llm_service=self.llm_service)
#         self.arc_agent = ArcOutlineAgent(llm_service=self.llm_service)
#         self.summary_agent = SummaryAgent(llm_service=self.llm_service)
#         self.content_agent = ContentAgent(llm_service=self.llm_service)
#         self.improve_agent = GenericImproveAgent(llm_service=self.llm_service)

#         # Validators
#         self.world_consistency_validator = WorldConsistencyValidator(llm_service=self.llm_service)

#         # Memory Fabric
#         self.episodic_layer = EpisodicLayer(recent_chapters=self.get_all_chapters())
#         self.semantic_layer = SemanticLayer()
#         # Initialize semantic layer with existing content
#         for chapter in self.get_all_chapters():
#             self.semantic_layer.update(chapter)
            
#         self.world_state_layer = WorldStateLayer(world_state_agent=self.world_state_agent) # This will need to be loaded/built
#         self.character_layer = CharacterLayer(character_agent=self.character_agent) # This will need to be loaded/built

#         self.memory_layers = [
#             self.episodic_layer, 
#             self.semantic_layer, 
#             self.world_state_layer,
#             self.character_layer
#         ]
#         # Pass the config dictionary from the ORM model, casting to satisfy linter
#         self.context_assembler = ContextAssembler(self.memory_layers, cast(dict, self.novel.config) or {})

#     def get_all_chapters(self) -> list[ChapterORM]:
#         """Helper to get all chapters from the novel object."""
#         return [
#             chapter
#             for volume in self.novel.volumes
#             for arc in volume.arcs
#             for chapter in arc.chapters
#         ]

#     def generate_new_volume(self):
#         """Generates a new volume for the novel."""
#         print("Generating new volume...")
        
#         novel_config_str = json.dumps(self.novel.config, ensure_ascii=False, indent=2)
        
#         prompt = f"""
# {ARCHITECT_PROMPT}

# # 任务: 规划新的卷

# 你正在为一部小说规划一个新的卷。这是小说的核心设定，请严格遵守：
# ```json
# {novel_config_str}
# ```

# 这是小说当前的结构：
# - 已有卷数: {len(self.novel.volumes)}
# - 已有章节总数: {len(self.get_all_chapters())}

# 你的任务是，基于小说的核心设定和当前进度，为 **第 {len(self.novel.volumes) + 1} 卷** 设计一个合适的标题和一段引人入胜的卷简介。

# **要求**:
# 1.  **卷标题 (title)**: 应该简洁、有力，能够概括这一卷的核心冲突或主题。
# 2.  **卷简介 (summary)**: 应该描述这一卷将要展开的主要情节线、核心悬念、以及主角将面临的关键挑战或成长。长度在200-300字之间。
# 3.  请严格按照以下JSON格式返回，不要包含任何额外的解释或文本：
#     {{
#       "title": "卷的标题",
#       "summary": "卷的简介..."
#     }}
# """

#         # 使用JSON模式强制返回有效JSON
#         response_str = self.llm_service.generate_text(
#             prompt=prompt,
#             response_format={"type": "json_object"}
#         )
        
#         # 使用安全的JSON解析工具
#         from ..utils.json_utils import safe_extract_json_with_fallback
        
#         fallback_data = {
#             "title": f"第 {len(self.novel.volumes) + 1} 卷",
#             "summary": "AI在规划新卷时遇到了点麻烦，但故事仍将继续。"
#         }
        
#         response_data = safe_extract_json_with_fallback(response_str, fallback_data)
#         summary_text = response_data.get("summary", fallback_data["summary"])
        
#         new_volume = VolumeORM(
#             title=response_data.get("title", fallback_data["title"]),
#             summary=summary_text,
#             blueprint=summary_text, # Populate both fields
#             novel_id=self.novel.id
#         )
#         self.novel.volumes.append(new_volume)
#         print(f"  - Volume '{new_volume.title}' created.")
            
#     def generate_new_arc(self):
#         """Generates a new plot arc for the current volume."""
#         print("Generating new arc...")
#         if not self.novel.volumes:
#             print("  - No volumes exist to add an arc to. Aborting.")
#             return

#         current_volume = self.novel.volumes[-1]
#         novel_config_str = json.dumps(self.novel.config, ensure_ascii=False, indent=2)

#         prompt = f"""
# {ARCHITECT_PROMPT}

# # 任务: 规划新的篇章 (Arc)

# 你正在为小说 **《{self.novel.title}》** 的 **第 {len(self.novel.volumes)} 卷: {current_volume.title}** 规划一个新的篇章。

# 这是小说的核心设定，请严格遵守：
# ```json
# {novel_config_str}
# ```

# 这是当前卷的简介：
# {current_volume.summary}

# 当前卷已有篇章数: {len(current_volume.arcs)}

# 你的任务是，基于小说和当前卷的设定，为 **第 {len(current_volume.arcs) + 1} 个篇章** 设计一个合适的标题和一段详细的篇章大纲。

# **要求**:
# 1.  **篇章标题 (title)**: 应该能概括这个篇章的核心事件。
# 2.  **篇章大纲 (summary)**: 应该详细说明这个篇章的起因、发展、高潮和结局。明确主角的目标，他们将遇到的关键人物和冲突，以及这个篇章结束后，故事将进入什么状态。长度在300-500字之间。
# 3.  请严格按照以下JSON格式返回，不要包含任何额外的解释或文本：
#     {{
#       "title": "篇章的标题",
#       "summary": "篇章的详细大纲..."
#     }}
# """
#         # 使用JSON模式强制返回有效JSON
#         response_str = self.llm_service.generate_text(
#             prompt=prompt,
#             response_format={"type": "json_object"}
#         )
        
#         # 使用安全的JSON解析工具
#         from ..utils.json_utils import safe_extract_json_with_fallback
        
#         fallback_data = {
#             "title": f"篇章 {len(current_volume.arcs) + 1}",
#             "summary": "AI在规划新篇章时遇到了点麻烦，但冒险仍在继续。"
#         }
        
#         response_data = safe_extract_json_with_fallback(response_str, fallback_data)
        
#         new_arc = ArcORM(
#             title=response_data.get("title", fallback_data["title"]),
#             summary=response_data.get("summary", fallback_data["summary"]),
#             volume_id=current_volume.id
#         )
#         current_volume.arcs.append(new_arc)
#         print(f"  - Arc '{new_arc.title}' created in Volume '{current_volume.title}'.")

#     def _run_quality_loop(self, chapter_draft: ChapterORM) -> ChapterORM:
#         """
#         Runs the generated chapter through the 'Validate & Improve' loop.
#         This method should operate on the draft and not commit changes to the main novel object.
#         """
#         max_retries = 2
#         # Work on a copy of the draft to avoid modifying it directly in the loop
#         current_draft = chapter_draft
        
#         for i in range(max_retries + 1):
#             print(f"\n--- Quality Loop: Iteration {i + 1}/{max_retries + 1} ---")
            
#             # 1. Run all validators
#             world_state = self.world_state_layer.state
#             world_validation = self.world_consistency_validator.execute(current_draft, world_state)
            
#             # 2. Check validation results
#             if world_validation.passed:
#                 print(f"  - Consistency check passed. Reason: {world_validation.reason}")
#                 if i > 0: # If it's not the first loop, the improvements worked
#                     print(f"  - Chapter quality improved and is now consistent.")
#                 return current_draft
#             else:
#                 print(f"  - Consistency check failed! Reason: {world_validation.reason}")
#                 if i < max_retries:
#                     print(f"  - Requesting improvements from the ImproveAgent...")
#                     # 3. If inconsistent, ask the improve agent for a fix
                    
#                     # Prepare arguments for the improve agent
#                     novel_config = cast(dict, self.novel.config) or {}
#                     feedback_list = [world_validation.reason] if world_validation.reason else ["The chapter is inconsistent with the world state."]

#                     improved_content = self.improve_agent.execute(
#                         original_content=cast(str, current_draft.content),
#                         summary=cast(str, current_draft.summary),
#                         feedback=feedback_list,
#                         language=novel_config.get("language", "Chinese"),
#                         word_count_min=novel_config.get("word_count_min", 300),
#                         word_count_max=novel_config.get("word_count_max", 1000)
#                     )
#                     # Use setattr to safely assign to the ORM model's attribute
#                     setattr(current_draft, 'content', improved_content)
#                     print(f"  - Content has been revised by the ImproveAgent. Retrying validation...")
#                 else:
#                     print(f"  - Max retries reached. Unable to fix chapter. Returning last inconsistent draft.")
#                     return current_draft
        
#         # This should not be reached, but as a fallback, return the last draft
#         return current_draft
        

#     def kickstart_novel(self) -> NovelORM:
#         """
#         Takes an existing novel ORM object and populates it with initial content.
#         The caller is responsible for committing the transaction.
#         """
#         print(f"Kickstarting novel '{self.novel.title}' (ID: {self.novel.id})...")
        
#         # The orchestrator will modify the 'novel' object in-place by adding
#         # volumes and arcs to its relationships.
#         if not self.novel.volumes:
#             print("  - Generating initial volume...")
#             self.generate_new_volume()
        
#         # This check assumes generate_new_volume was successful
#         if self.novel.volumes and not self.novel.volumes[0].arcs:
#             print("  - Generating initial arc...")
#             self.generate_new_arc()

#         # The 'novel' object is now dirty with new volumes and arcs.
#         # The calling function will handle the commit.
#         print(f"Kickstart for novel '{self.novel.title}' complete. Changes are ready to be committed.")
#         return self.novel


#     def generate_new_chapter_for_arc(self, arc: ArcORM, config_override: Optional[ChapterCreateConfig] = None) -> ChapterORM:
#         """
#         Generates a new chapter for a given arc, applying an optional configuration override.
#         """
#         print(f"\n--- Generating New Chapter for Arc: '{arc.title}' ---")

#         # 1. Assemble context
#         context_query = f"What is the immediate context for starting a new chapter in the arc '{arc.title}'?"
#         context = self.context_assembler.assemble(context_query)

#         # 2. Determine configuration
#         novel_config = cast(dict, self.novel.config) or {}
#         if config_override:
#             # Merge override config with novel's base config
#             # Override takes precedence
#             final_config = {
#                 "word_count_min": novel_config.get("word_count_min", 1000),
#                 "word_count_max": novel_config.get("word_count_max", 10000),
#                 "language": novel_config.get("language", "Chinese"),
#                 **config_override.model_dump(exclude_unset=True) # type: ignore
#             }
#         else:
#             final_config = {
#                 "word_count_min": novel_config.get("word_count_min", 1000),
#                 "word_count_max": novel_config.get("word_count_max", 10000),
#                 "language": novel_config.get("language", "Chinese"),
#                 "summary": "Continue the story logically from the previous chapter.",
#                 "existing_title": None,
#             }
            
#         print(f"  - Using Final Config: {final_config}")

#         # 3. Generate content using the ContentAgent
#         raw_response = self.content_agent.execute(
#             summary=final_config.get("summary", ""),
#             context=context,
#             language=final_config.get("language", "Chinese"),
#             word_count_min=final_config.get("word_count_min", 1000),
#             word_count_max=final_config.get("word_count_max", 10000),
#             existing_title=final_config.get("existing_title")
#         )

#         # 4. Parse the response and create a draft Chapter object
#         # 使用安全的JSON解析工具
#         from ..utils.json_utils import safe_extract_json_with_fallback
        
#         fallback_data = {
#             "title": "Untitled Chapter",
#             "summary": "No summary provided.",
#             "content": "No content generated."
#         }
        
#         generated_data = safe_extract_json_with_fallback(raw_response, fallback_data)
        
#         chapter_draft = ChapterORM(
#             title=generated_data.get("title", fallback_data["title"]),
#             summary=generated_data.get("summary", fallback_data["summary"]),
#             content=generated_data.get("content", fallback_data["content"]),
#             arc_id=arc.id
#         )
#         print(f"  - Draft for chapter '{chapter_draft.title}' generated.")

#         # 5. Run the draft through the quality loop
#         final_chapter = self._run_quality_loop(chapter_draft)

#         self.context_assembler.update(final_chapter.content)

#         # 6. Add the finalized chapter to the arc
#         arc.chapters.append(final_chapter)
#         print(f"  - Chapter '{final_chapter.title}' finalized and added to arc '{arc.title}'.")
        
#         return final_chapter


#     def generate_new_chapter(self) -> ChapterORM | None:
#         """
#         Finds the last arc in the novel and generates a new chapter for it.
#         This is a high-level convenience method.
#         """
#         if not self.novel.volumes or not self.novel.volumes[-1].arcs:
#             print("No arcs available to add a chapter to. Please generate a volume and arc first.")
#             return None

#         last_arc = self.novel.volumes[-1].arcs[-1]
#         return self.generate_new_chapter_for_arc(last_arc)

# # The following code was related to a previous implementation and is no longer used.
# # It is commented out to resolve linting errors and can be safely removed.
# #
# # if __name__ == '__main__':
# #     from ...db.session import SessionLocal
# #     from ...crud import novel as novel_crud
# #     # This is a sample of how to run the orchestrator
# #     db = SessionLocal()
# #     # Get or create a novel to work with
# #     test_novel = novel_crud.get_or_create_novel(db, novel_id=1)
# # 
# #     # Create an LLM service instance
# #     llm_service = LLMService()
# # 
# #     # Instantiate the orchestrator
# #     orchestrator = Orchestrator(novel=test_novel, llm_service=llm_service)
# # 
# #     # Run a cycle
# #     orchestrator.run_cycle()
# # 
# #     # Commit changes made by the orchestrator
# #     novel_crud.update_novel(db=db, novel=test_novel)
# # 
# #     db.close() 