"""
智能模型选择器，根据任务复杂度和上下文自动选择最适合的模型
"""
from typing import Dict, List, Any, Optional, Tuple
import logging
import re
from enum import Enum
from ...services.llm_service import LLMService, TaskType, ModelConfig

logger = logging.getLogger(__name__)

class ComplexityLevel(Enum):
    """任务复杂度级别"""
    SIMPLE = "simple"
    MEDIUM = "medium"
    COMPLEX = "complex"
    VERY_COMPLEX = "very_complex"

class ModelSelector:
    """
    智能模型选择器，根据任务特征自动选择最适合的模型
    """
    
    def __init__(self, llm_service: LLMService):
        """初始化模型选择器"""
        self.llm_service = llm_service
        
        # 复杂度评估权重
        self.complexity_weights = {
            "prompt_length": 0.3,
            "context_length": 0.25,
            "task_type": 0.2,
            "output_requirements": 0.15,
            "creativity_level": 0.1
        }
        
        # 任务类型复杂度映射
        self.task_complexity_map = {
            TaskType.CREATIVE_WRITING: ComplexityLevel.COMPLEX,
            TaskType.PLOT_DEVELOPMENT: ComplexityLevel.VERY_COMPLEX,
            TaskType.CHARACTER_DEVELOPMENT: ComplexityLevel.COMPLEX,
            TaskType.DIALOGUE: ComplexityLevel.MEDIUM,
            TaskType.WORLD_BUILDING: ComplexityLevel.VERY_COMPLEX,
            TaskType.EDITING: ComplexityLevel.MEDIUM,
            TaskType.ANALYSIS: ComplexityLevel.COMPLEX
        }
        
        # 复杂度对应的模型偏好
        self.complexity_model_preferences = {
            ComplexityLevel.SIMPLE: {
                "preferred_providers": ["openai", "anthropic"],
                "min_context_length": 4000,
                "max_cost_per_1k": 0.005,
                "preferred_strengths": ["快速响应", "成本效益"]
            },
            ComplexityLevel.MEDIUM: {
                "preferred_providers": ["openai", "anthropic", "google"],
                "min_context_length": 8000,
                "max_cost_per_1k": 0.01,
                "preferred_strengths": ["对话", "内容生成", "逻辑推理"]
            },
            ComplexityLevel.COMPLEX: {
                "preferred_providers": ["anthropic", "openai", "google"],
                "min_context_length": 16000,
                "max_cost_per_1k": 0.02,
                "preferred_strengths": ["创意写作", "深度分析", "复杂推理"]
            },
            ComplexityLevel.VERY_COMPLEX: {
                "preferred_providers": ["anthropic", "google", "openai"],
                "min_context_length": 32000,
                "max_cost_per_1k": 0.05,
                "preferred_strengths": ["长文本处理", "综合分析", "创意写作"]
            }
        }
    
    def analyze_task_complexity(self, prompt: str, context: str = "", 
                               task_type: Optional[TaskType] = None,
                               expected_output_length: int = 1000,
                               creativity_required: bool = True) -> ComplexityLevel:
        """
        分析任务复杂度
        
        Args:
            prompt: 任务提示
            context: 上下文信息
            task_type: 任务类型
            expected_output_length: 期望输出长度
            creativity_required: 是否需要创意
            
        Returns:
            任务复杂度级别
        """
        scores = {}
        
        # 1. 提示长度评分
        prompt_length = len(prompt)
        if prompt_length < 500:
            scores["prompt_length"] = 1
        elif prompt_length < 1500:
            scores["prompt_length"] = 2
        elif prompt_length < 3000:
            scores["prompt_length"] = 3
        else:
            scores["prompt_length"] = 4
        
        # 2. 上下文长度评分
        context_length = len(context)
        if context_length < 1000:
            scores["context_length"] = 1
        elif context_length < 5000:
            scores["context_length"] = 2
        elif context_length < 15000:
            scores["context_length"] = 3
        else:
            scores["context_length"] = 4
        
        # 3. 任务类型评分
        if task_type:
            task_complexity = self.task_complexity_map.get(task_type, ComplexityLevel.MEDIUM)
            complexity_score_map = {
                ComplexityLevel.SIMPLE: 1,
                ComplexityLevel.MEDIUM: 2,
                ComplexityLevel.COMPLEX: 3,
                ComplexityLevel.VERY_COMPLEX: 4
            }
            scores["task_type"] = complexity_score_map[task_complexity]
        else:
            scores["task_type"] = 2
        
        # 4. 输出要求评分
        if expected_output_length < 500:
            scores["output_requirements"] = 1
        elif expected_output_length < 2000:
            scores["output_requirements"] = 2
        elif expected_output_length < 5000:
            scores["output_requirements"] = 3
        else:
            scores["output_requirements"] = 4
        
        # 5. 创意水平评分
        creativity_keywords = ["创意", "想象", "原创", "创新", "艺术", "故事", "情节", "角色"]
        creativity_score = 1
        if creativity_required:
            creativity_score += 1
        
        # 检查提示中的创意关键词
        prompt_lower = prompt.lower()
        creativity_count = sum(1 for keyword in creativity_keywords if keyword in prompt_lower)
        if creativity_count > 2:
            creativity_score += 1
        if creativity_count > 5:
            creativity_score += 1
        
        scores["creativity_level"] = min(creativity_score, 4)
        
        # 计算加权总分
        total_score = sum(
            scores[factor] * self.complexity_weights[factor]
            for factor in scores
        )
        
        # 根据总分确定复杂度级别
        if total_score <= 1.5:
            return ComplexityLevel.SIMPLE
        elif total_score <= 2.5:
            return ComplexityLevel.MEDIUM
        elif total_score <= 3.5:
            return ComplexityLevel.COMPLEX
        else:
            return ComplexityLevel.VERY_COMPLEX
    
    def select_best_model(self, prompt: str, context: str = "",
                         task_type: Optional[TaskType] = None,
                         expected_output_length: int = 1000,
                         creativity_required: bool = True,
                         budget_constraint: Optional[float] = None) -> Tuple[str, ComplexityLevel, Dict[str, Any]]:
        """
        选择最适合的模型
        
        Args:
            prompt: 任务提示
            context: 上下文信息
            task_type: 任务类型
            expected_output_length: 期望输出长度
            creativity_required: 是否需要创意
            budget_constraint: 预算约束（每1k tokens的最大成本）
            
        Returns:
            (选择的模型ID, 复杂度级别, 选择理由)
        """
        # 分析任务复杂度
        complexity = self.analyze_task_complexity(
            prompt, context, task_type, expected_output_length, creativity_required
        )
        
        # 获取复杂度偏好
        preferences = self.complexity_model_preferences[complexity]
        
        # 获取可用模型
        available_models = self.llm_service.get_available_models()
        
        # 筛选候选模型
        candidates = []
        
        for model_id, model_config in available_models.items():
            # 检查提供商偏好
            provider_match = any(
                pref in model_config.provider.value 
                for pref in preferences["preferred_providers"]
            )
            
            # 检查上下文长度要求
            context_adequate = model_config.context_length >= preferences["min_context_length"]
            
            # 检查成本约束
            cost_acceptable = True
            if budget_constraint:
                cost_acceptable = model_config.cost_per_1k_tokens <= budget_constraint
            else:
                cost_acceptable = model_config.cost_per_1k_tokens <= preferences["max_cost_per_1k"]
            
            # 检查能力匹配
            strength_match = any(
                strength in model_config.strengths 
                for strength in preferences["preferred_strengths"]
            )
            
            # 计算匹配分数
            score = 0
            if provider_match:
                score += 3
            if context_adequate:
                score += 2
            if cost_acceptable:
                score += 2
            if strength_match:
                score += 1
            
            # 额外的任务特定加分
            if task_type:
                task_specific_strengths = self._get_task_specific_strengths(task_type)
                task_match = any(
                    strength in model_config.strengths 
                    for strength in task_specific_strengths
                )
                if task_match:
                    score += 2
            
            if score > 0:
                candidates.append((model_id, model_config, score))
        
        # 按分数排序
        candidates.sort(key=lambda x: x[2], reverse=True)
        
        if not candidates:
            # 如果没有合适的候选者，使用当前LLM服务的模型
            default_model = self.llm_service.current_model or "moonshot-v1-8k"
            logger.warning(f"No suitable models found, using current model: {default_model}")
            return default_model, complexity, {
                "reason": "使用当前模型，因为没有找到合适的候选模型",
                "complexity": complexity.value,
                "candidates_count": 0
            }
        
        # 选择最佳模型
        best_model_id, best_model_config, best_score = candidates[0]
        
        selection_reason = {
            "reason": f"基于任务复杂度({complexity.value})和模型能力匹配选择",
            "complexity": complexity.value,
            "model_strengths": best_model_config.strengths,
            "match_score": best_score,
            "candidates_count": len(candidates),
            "cost_per_1k": best_model_config.cost_per_1k_tokens,
            "context_length": best_model_config.context_length
        }
        
        logger.info(f"Selected model {best_model_id} for {complexity.value} task with score {best_score}")
        
        return best_model_id, complexity, selection_reason
    
    def _get_task_specific_strengths(self, task_type: TaskType) -> List[str]:
        """获取任务特定的所需能力"""
        task_strengths = {
            TaskType.CREATIVE_WRITING: ["创意写作", "内容生成", "情感表达"],
            TaskType.PLOT_DEVELOPMENT: ["逻辑推理", "结构化输出", "综合分析"],
            TaskType.CHARACTER_DEVELOPMENT: ["创意写作", "心理分析", "对话"],
            TaskType.DIALOGUE: ["对话", "语言风格", "情感表达"],
            TaskType.WORLD_BUILDING: ["长文本处理", "综合分析", "创意写作"],
            TaskType.EDITING: ["文本分析", "语言优化", "结构化输出"],
            TaskType.ANALYSIS: ["深度分析", "复杂推理", "逻辑推理"]
        }
        
        return task_strengths.get(task_type, ["通用任务"])
    
    def get_model_recommendations(self, task_type: TaskType, 
                                 complexity: Optional[ComplexityLevel] = None) -> List[Dict[str, Any]]:
        """
        获取任务类型的模型推荐
        
        Args:
            task_type: 任务类型
            complexity: 复杂度级别（可选）
            
        Returns:
            推荐模型列表
        """
        if complexity is None:
            complexity = self.task_complexity_map.get(task_type, ComplexityLevel.MEDIUM)
        
        preferences = self.complexity_model_preferences[complexity]
        available_models = self.llm_service.get_available_models()
        task_strengths = self._get_task_specific_strengths(task_type)
        
        recommendations = []
        
        for model_id, model_config in available_models.items():
            # 计算推荐分数
            score = 0
            reasons = []
            
            # 提供商匹配
            if any(pref in model_config.provider.value for pref in preferences["preferred_providers"]):
                score += 3
                reasons.append("提供商匹配")
            
            # 能力匹配
            strength_matches = [s for s in model_config.strengths if s in preferences["preferred_strengths"]]
            if strength_matches:
                score += len(strength_matches)
                reasons.append(f"能力匹配: {', '.join(strength_matches)}")
            
            # 任务特定能力匹配
            task_matches = [s for s in model_config.strengths if s in task_strengths]
            if task_matches:
                score += len(task_matches) * 2
                reasons.append(f"任务特定能力: {', '.join(task_matches)}")
            
            # 成本效益
            if model_config.cost_per_1k_tokens <= preferences["max_cost_per_1k"]:
                score += 1
                reasons.append("成本合理")
            
            # 上下文长度
            if model_config.context_length >= preferences["min_context_length"]:
                score += 1
                reasons.append("上下文长度充足")
            
            if score > 0:
                recommendations.append({
                    "model_id": model_id,
                    "model_name": model_config.name,
                    "score": score,
                    "reasons": reasons,
                    "cost_per_1k": model_config.cost_per_1k_tokens,
                    "context_length": model_config.context_length,
                    "strengths": model_config.strengths
                })
        
        # 按分数排序
        recommendations.sort(key=lambda x: x["score"], reverse=True)
        
        return recommendations[:5]  # 返回前5个推荐
    
    def explain_model_choice(self, model_id: str, task_type: TaskType, 
                           complexity: ComplexityLevel) -> str:
        """
        解释模型选择的原因
        
        Args:
            model_id: 选择的模型ID
            task_type: 任务类型
            complexity: 复杂度级别
            
        Returns:
            解释文本
        """
        available_models = self.llm_service.get_available_models()
        model_config = available_models.get(model_id)
        
        if not model_config:
            return f"模型 {model_id} 不在可用模型列表中。"
        
        explanation_parts = [
            f"为 {task_type.value} 任务选择了 {model_config.name}，",
            f"任务复杂度评估为 {complexity.value}。"
        ]
        
        # 添加模型优势说明
        if model_config.strengths:
            explanation_parts.append(f"该模型的优势包括：{', '.join(model_config.strengths)}。")
        
        # 添加成本信息
        explanation_parts.append(f"预估成本为每1k tokens ${model_config.cost_per_1k_tokens:.4f}。")
        
        # 添加上下文长度信息
        explanation_parts.append(f"支持最大 {model_config.context_length} tokens的上下文长度。")
        
        return " ".join(explanation_parts)
