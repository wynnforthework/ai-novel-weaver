"""
模型选择可视化工具，用于展示模型选择的过程和结果
"""
import os
import json
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from ..model_selection.model_selector import ModelSelector, ComplexityLevel
from ...services.llm_service import TaskType

class ModelSelectionVisualizer:
    """
    模型选择可视化工具，提供各种图表和报告来展示模型选择的过程和结果
    """
    
    def __init__(self, model_selector: ModelSelector):
        """初始化可视化工具"""
        self.model_selector = model_selector
        self.output_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations')
        os.makedirs(self.output_dir, exist_ok=True)
    
    def visualize_complexity_analysis(self, prompt: str, context: str, 
                                     task_type: Optional[TaskType] = None,
                                     expected_output_length: int = 1000,
                                     creativity_required: bool = True,
                                     save_path: Optional[str] = None) -> str:
        """
        可视化任务复杂度分析结果
        
        Args:
            prompt: 任务提示
            context: 上下文信息
            task_type: 任务类型
            expected_output_length: 期望输出长度
            creativity_required: 是否需要创意
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            保存的图表路径
        """
        # 获取复杂度分析结果
        complexity = self.model_selector.analyze_task_complexity(
            prompt, context, task_type, expected_output_length, creativity_required
        )
        
        # 获取各因素的分数
        prompt_length = len(prompt)
        context_length = len(context)
        
        # 计算各因素的分数
        scores = {}
        
        # 1. 提示长度评分
        if prompt_length < 500:
            scores["prompt_length"] = 1
        elif prompt_length < 1500:
            scores["prompt_length"] = 2
        elif prompt_length < 3000:
            scores["prompt_length"] = 3
        else:
            scores["prompt_length"] = 4
        
        # 2. 上下文长度评分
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
            task_complexity = self.model_selector.task_complexity_map.get(task_type, ComplexityLevel.MEDIUM)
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
        
        # 创建图表
        plt.figure(figsize=(12, 8))
        
        # 创建雷达图
        categories = list(scores.keys())
        N = len(categories)
        
        # 计算每个类别的角度
        angles = [n / float(N) * 2 * np.pi for n in range(N)]
        angles += angles[:1]  # 闭合雷达图
        
        # 提取分数
        values = list(scores.values())
        values += values[:1]  # 闭合雷达图
        
        # 绘制雷达图
        ax = plt.subplot(111, polar=True)
        plt.xticks(angles[:-1], categories, size=12)
        plt.yticks([1, 2, 3, 4], ['简单', '中等', '复杂', '非常复杂'], color='grey', size=10)
        plt.ylim(0, 4)
        
        # 绘制多边形
        ax.plot(angles, values, linewidth=2, linestyle='solid')
        ax.fill(angles, values, alpha=0.4)
        
        # 添加标题和说明
        plt.title(f'任务复杂度分析: {complexity.value}', size=15)
        
        # 添加任务类型和输出长度信息
        task_info = f"任务类型: {task_type.value if task_type else '未指定'}"
        output_info = f"预期输出长度: {expected_output_length} 字符"
        plt.figtext(0.5, 0.01, f"{task_info} | {output_info}", ha='center')
        
        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, 'complexity_analysis.png')
        
        plt.tight_layout()
        plt.savefig(save_path)
        plt.close()
        
        return save_path
    
    def visualize_model_recommendations(self, task_type: TaskType, 
                                       complexity: Optional[ComplexityLevel] = None,
                                       save_path: Optional[str] = None) -> str:
        """
        可视化模型推荐结果
        
        Args:
            task_type: 任务类型
            complexity: 复杂度级别
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            保存的图表路径
        """
        # 获取模型推荐
        recommendations = self.model_selector.get_model_recommendations(task_type, complexity)
        
        # 提取前10个推荐
        top_recommendations = recommendations[:10]
        
        # 创建图表
        plt.figure(figsize=(12, 8))
        
        # 提取模型名称和分数
        model_names = [rec['model_name'] for rec in top_recommendations]
        scores = [rec['score'] for rec in top_recommendations]
        
        # 创建水平条形图
        y_pos = np.arange(len(model_names))
        plt.barh(y_pos, scores, align='center', alpha=0.7)
        plt.yticks(y_pos, model_names)
        
        # 添加标签和标题
        plt.xlabel('推荐分数')
        plt.title(f'任务类型 {task_type.value} 的模型推荐')
        
        # 添加复杂度信息
        if complexity:
            plt.figtext(0.5, 0.01, f"任务复杂度: {complexity.value}", ha='center')
        
        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, 'model_recommendations.png')
        
        plt.tight_layout()
        plt.savefig(save_path)
        plt.close()
        
        return save_path
    
    def visualize_model_comparison(self, task_type: TaskType, 
                                  model_ids: List[str],
                                  save_path: Optional[str] = None) -> str:
        """
        比较多个模型在不同维度上的性能
        
        Args:
            task_type: 任务类型
            model_ids: 要比较的模型ID列表
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            保存的图表路径
        """
        # 获取可用模型
        available_models = self.model_selector.llm_service.get_available_models()
        
        # 筛选出要比较的模型
        models_to_compare = {}
        for model_id in model_ids:
            if model_id in available_models:
                models_to_compare[model_id] = available_models[model_id]
        
        if not models_to_compare:
            raise ValueError("没有找到可比较的模型")
        
        # 定义比较维度
        dimensions = [
            "上下文长度",
            "成本效益",
            "创意能力",
            "逻辑推理",
            "任务匹配度"
        ]
        
        # 为每个模型计算各维度的分数
        model_scores = {}
        for model_id, model_config in models_to_compare.items():
            scores = []
            
            # 上下文长度分数 (1-5)
            context_score = min(model_config.context_length / 10000, 5)
            scores.append(context_score)
            
            # 成本效益分数 (5为最低成本，1为最高成本)
            cost_score = max(5 - model_config.cost_per_1k_tokens * 100, 1)
            scores.append(cost_score)
            
            # 创意能力分数
            creativity_score = 3  # 默认中等
            if "创意写作" in model_config.strengths:
                creativity_score += 1
            if "内容生成" in model_config.strengths:
                creativity_score += 0.5
            if "情感表达" in model_config.strengths:
                creativity_score += 0.5
            scores.append(min(creativity_score, 5))
            
            # 逻辑推理分数
            reasoning_score = 3  # 默认中等
            if "逻辑推理" in model_config.strengths:
                reasoning_score += 1
            if "复杂推理" in model_config.strengths:
                reasoning_score += 1
            if "深度分析" in model_config.strengths:
                reasoning_score += 0.5
            scores.append(min(reasoning_score, 5))
            
            # 任务匹配度分数
            task_specific_strengths = self.model_selector._get_task_specific_strengths(task_type)
            match_score = 3  # 默认中等
            for strength in task_specific_strengths:
                if strength in model_config.strengths:
                    match_score += 0.7
            scores.append(min(match_score, 5))
            
            model_scores[model_config.name] = scores
        
        # 创建图表
        plt.figure(figsize=(10, 8))
        
        # 计算每个维度的角度
        N = len(dimensions)
        angles = [n / float(N) * 2 * np.pi for n in range(N)]
        angles += angles[:1]  # 闭合雷达图
        
        # 设置雷达图
        ax = plt.subplot(111, polar=True)
        plt.xticks(angles[:-1], dimensions, size=12)
        plt.yticks([1, 2, 3, 4, 5], ['1', '2', '3', '4', '5'], color='grey', size=10)
        plt.ylim(0, 5)
        
        # 为每个模型绘制雷达图
        colors = ['b', 'r', 'g', 'c', 'm', 'y', 'k']
        for i, (model_name, scores) in enumerate(model_scores.items()):
            color = colors[i % len(colors)]
            scores_closed = scores + [scores[0]]
            ax.plot(angles, scores_closed, linewidth=2, linestyle='solid', color=color, label=model_name)
            ax.fill(angles, scores_closed, alpha=0.1, color=color)
        
        # 添加图例
        plt.legend(loc='upper right', bbox_to_anchor=(0.1, 0.1))
        
        # 添加标题
        plt.title(f'模型比较: {task_type.value}', size=15)
        
        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, 'model_comparison.png')
        
        plt.tight_layout()
        plt.savefig(save_path)
        plt.close()
        
        return save_path
    
    def generate_selection_report(self, prompt: str, context: str, 
                                 task_type: TaskType,
                                 expected_output_length: int = 1000,
                                 creativity_required: bool = True,
                                 save_path: Optional[str] = None) -> Dict[str, Any]:
        """
        生成完整的模型选择报告，包括复杂度分析、模型选择和推荐
        
        Args:
            prompt: 任务提示
            context: 上下文信息
            task_type: 任务类型
            expected_output_length: 期望输出长度
            creativity_required: 是否需要创意
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            包含报告信息和图表路径的字典
        """
        # 分析任务复杂度
        complexity = self.model_selector.analyze_task_complexity(
            prompt, context, task_type, expected_output_length, creativity_required
        )
        
        # 选择最佳模型
        model_id, _, selection_reason = self.model_selector.select_best_model(
            prompt, context, task_type, expected_output_length, creativity_required
        )
        
        # 获取模型推荐
        recommendations = self.model_selector.get_model_recommendations(task_type, complexity)
        
        # 生成复杂度分析图表
        complexity_chart_path = self.visualize_complexity_analysis(
            prompt, context, task_type, expected_output_length, creativity_required
        )
        
        # 生成模型推荐图表
        recommendations_chart_path = self.visualize_model_recommendations(task_type, complexity)
        
        # 生成模型比较图表
        top_model_ids = [rec['model_id'] for rec in recommendations[:3]]
        if model_id not in top_model_ids:
            top_model_ids.append(model_id)
        
        comparison_chart_path = self.visualize_model_comparison(task_type, top_model_ids)
        
        # 创建报告
        report = {
            "task_info": {
                "task_type": task_type.value,
                "prompt_length": len(prompt),
                "context_length": len(context),
                "expected_output_length": expected_output_length,
                "creativity_required": creativity_required
            },
            "complexity_analysis": {
                "complexity_level": complexity.value,
                "chart_path": complexity_chart_path
            },
            "model_selection": {
                "selected_model": model_id,
                "selection_reason": selection_reason
            },
            "model_recommendations": {
                "recommendations": recommendations[:5],
                "chart_path": recommendations_chart_path
            },
            "model_comparison": {
                "compared_models": top_model_ids,
                "chart_path": comparison_chart_path
            }
        }
        
        # 保存报告
        if save_path is None:
            save_path = os.path.join(self.output_dir, 'model_selection_report.json')
        
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return report
