"""
模型选择优化器，用于自动调整模型选择策略，以达到最佳的质量和成本平衡
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from ..model_selection.model_selector import ModelSelector, ComplexityLevel
from ..model_selection.dashboard import ModelSelectionDashboard
from ..model_selection.performance_analyzer import ModelPerformanceAnalyzer
from ...services.llm_service import LLMService, TaskType

logger = logging.getLogger(__name__)

class ModelSelectionOptimizer:
    """
    模型选择优化器，用于自动调整模型选择策略，以达到最佳的质量和成本平衡
    """
    
    def __init__(self, llm_service: LLMService):
        """初始化优化器"""
        self.llm_service = llm_service
        self.model_selector = ModelSelector(llm_service)
        self.performance_analyzer = ModelPerformanceAnalyzer(llm_service)
        self.output_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations', 'optimizer')
        os.makedirs(self.output_dir, exist_ok=True)
    
    def optimize_task_model_mapping(self, task_type: TaskType, 
                                  quality_weight: float = 0.7,
                                  cost_weight: float = 0.3,
                                  max_budget: Optional[float] = None,
                                  save_path: Optional[str] = None) -> Dict[str, Any]:
        """
        优化特定任务类型的模型选择策略
        
        Args:
            task_type: 任务类型
            quality_weight: 质量权重 (0-1)
            cost_weight: 成本权重 (0-1)
            max_budget: 最大预算（每1k tokens的成本）
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            优化结果
        """
        logger.info(f"Optimizing model selection for task type: {task_type.value}")
        
        # 运行基准测试，评估模型性能
        benchmark_results = self.performance_analyzer.run_benchmark(
            task_type=task_type,
            num_samples=3
        )
        
        # 提取平均性能数据
        avg_performance = benchmark_results["average_performance"]
        
        # 计算每个模型的综合得分
        model_scores = {}
        for model_id, perf in avg_performance.items():
            # 跳过失败的模型
            if perf["success_rate"] < 50:
                continue
            
            # 获取模型配置
            model_config = self.llm_service.available_models.get(model_id)
            if not model_config:
                continue
            
            # 计算质量分数（基于生成速度和成功率）
            quality_score = (
                (1 / perf["generation_time"]) * 0.5 +  # 生成速度（越快越好）
                (perf["success_rate"] / 100) * 0.5     # 成功率
            ) / 1.5  # 归一化到0-1范围
            
            # 计算成本分数（基于成本，越低越好）
            max_cost = 0.02  # 假设的最高成本
            cost_score = 1 - min(perf["cost"] / max_cost, 1)  # 归一化到0-1范围
            
            # 计算综合得分
            combined_score = quality_weight * quality_score + cost_weight * cost_score
            
            # 如果有预算约束，排除超出预算的模型
            if max_budget is not None and perf["cost"] > max_budget:
                continue
            
            # 保存得分
            model_scores[model_id] = {
                "model_name": model_config.name,
                "quality_score": quality_score,
                "cost_score": cost_score,
                "combined_score": combined_score,
                "generation_time": perf["generation_time"],
                "success_rate": perf["success_rate"],
                "cost": perf["cost"]
            }
        
        # 按综合得分排序
        sorted_models = sorted(
            model_scores.items(),
            key=lambda x: x[1]["combined_score"],
            reverse=True
        )
        
        # 选择最佳模型
        if sorted_models:
            best_model_id, best_model_score = sorted_models[0]
        else:
            # 如果没有符合条件的模型，使用当前LLM服务的模型
            best_model_id = self.llm_service.current_model or "moonshot-v1-8k"
            best_model_score = {
                "model_name": "Current Model",
                "quality_score": 0.8,
                "cost_score": 0.5,
                "combined_score": 0.7,
                "generation_time": 2.0,
                "success_rate": 95.0,
                "cost": 0.01
            }
        
        # 更新LLM服务的模型映射
        self.llm_service.set_model_for_task(task_type, best_model_id)
        
        # 创建优化结果
        optimization_result = {
            "task_type": task_type.value,
            "quality_weight": quality_weight,
            "cost_weight": cost_weight,
            "max_budget": max_budget,
            "best_model": {
                "model_id": best_model_id,
                "model_name": best_model_score["model_name"],
                "quality_score": best_model_score["quality_score"],
                "cost_score": best_model_score["cost_score"],
                "combined_score": best_model_score["combined_score"],
                "generation_time": best_model_score["generation_time"],
                "success_rate": best_model_score["success_rate"],
                "cost": best_model_score["cost"]
            },
            "all_models": {model_id: score for model_id, score in sorted_models},
            "timestamp": datetime.now().isoformat()
        }
        
        # 保存优化结果
        if save_path is None:
            save_path = os.path.join(self.output_dir, f"optimization_{task_type.value}.json")
        
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(optimization_result, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Selected best model for {task_type.value}: {best_model_id}")
        
        return optimization_result
    
    def optimize_all_task_models(self, quality_weight: float = 0.7,
                               cost_weight: float = 0.3,
                               max_budget: Optional[float] = None) -> Dict[TaskType, Dict[str, Any]]:
        """
        优化所有任务类型的模型选择策略
        
        Args:
            quality_weight: 质量权重 (0-1)
            cost_weight: 成本权重 (0-1)
            max_budget: 最大预算（每1k tokens的成本）
            
        Returns:
            所有任务类型的优化结果
        """
        logger.info("Optimizing model selection for all task types")
        
        # 获取所有任务类型
        task_types = [
            TaskType.CREATIVE_WRITING,
            TaskType.PLOT_DEVELOPMENT,
            TaskType.CHARACTER_DEVELOPMENT,
            TaskType.DIALOGUE,
            TaskType.WORLD_BUILDING,
            TaskType.EDITING,
            TaskType.ANALYSIS
        ]
        
        # 优化每个任务类型的模型选择
        results = {}
        for task_type in task_types:
            try:
                result = self.optimize_task_model_mapping(
                    task_type=task_type,
                    quality_weight=quality_weight,
                    cost_weight=cost_weight,
                    max_budget=max_budget,
                    save_path=os.path.join(self.output_dir, f"optimization_{task_type.value}.json")
                )
                results[task_type] = result
            except Exception as e:
                logger.error(f"Error optimizing model selection for {task_type.value}: {e}")
                results[task_type] = {"error": str(e)}
        
        # 保存总体优化结果
        summary = {
            "quality_weight": quality_weight,
            "cost_weight": cost_weight,
            "max_budget": max_budget,
            "timestamp": datetime.now().isoformat(),
            "results": {task_type.value: result for task_type, result in results.items()}
        }
        
        with open(os.path.join(self.output_dir, "optimization_summary.json"), 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        return results
    
    def visualize_optimization_results(self, results: Dict[TaskType, Dict[str, Any]],
                                     save_path: Optional[str] = None) -> str:
        """
        可视化优化结果
        
        Args:
            results: 优化结果
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            保存的图表路径
        """
        import matplotlib.pyplot as plt
        import numpy as np
        
        # 提取数据
        task_types = []
        best_models = []
        quality_scores = []
        cost_scores = []
        combined_scores = []
        
        for task_type, result in results.items():
            if "error" in result:
                continue
            
            task_types.append(task_type.value)
            best_model = result["best_model"]
            best_models.append(best_model["model_name"])
            quality_scores.append(best_model["quality_score"])
            cost_scores.append(best_model["cost_score"])
            combined_scores.append(best_model["combined_score"])
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # 设置x轴位置
        x = np.arange(len(task_types))
        width = 0.25
        
        # 绘制条形图
        bars1 = ax.bar(x - width, quality_scores, width, label='质量得分')
        bars2 = ax.bar(x, cost_scores, width, label='成本得分')
        bars3 = ax.bar(x + width, combined_scores, width, label='综合得分')
        
        # 添加标签和标题
        ax.set_xlabel('任务类型')
        ax.set_ylabel('得分')
        ax.set_title('模型选择优化结果')
        ax.set_xticks(x)
        ax.set_xticklabels(task_types)
        ax.legend()
        
        # 添加最佳模型标签
        for i, model in enumerate(best_models):
            ax.annotate(model,
                       (x[i], 0.05),
                       xytext=(0, -25),
                       textcoords='offset points',
                       ha='center', va='top',
                       rotation=45)
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, "optimization_results.png")
        
        plt.savefig(save_path)
        plt.close()
        
        return save_path
    
    def apply_optimization_to_complexity_mapping(self, optimization_results: Dict[TaskType, Dict[str, Any]]) -> None:
        """
        将优化结果应用到复杂度映射
        
        Args:
            optimization_results: 优化结果
        """
        logger.info("Applying optimization results to complexity mapping")
        
        # 获取所有任务类型的最佳模型
        task_models = {}
        for task_type, result in optimization_results.items():
            if "error" in result:
                continue
            
            best_model_id = result["best_model"]["model_id"]
            task_models[task_type] = best_model_id
        
        # 更新模型选择器的复杂度映射
        for task_type, model_id in task_models.items():
            # 获取模型配置
            model_config = self.llm_service.available_models.get(model_id)
            if not model_config:
                continue
            
            # 根据模型性能和成本，估计适合的复杂度级别
            if model_config.cost_per_1k_tokens < 0.002:
                # 低成本模型适合简单任务
                self.model_selector.task_complexity_map[task_type] = ComplexityLevel.SIMPLE
            elif model_config.cost_per_1k_tokens < 0.005:
                # 中等成本模型适合中等复杂度任务
                self.model_selector.task_complexity_map[task_type] = ComplexityLevel.MEDIUM
            elif model_config.cost_per_1k_tokens < 0.01:
                # 较高成本模型适合复杂任务
                self.model_selector.task_complexity_map[task_type] = ComplexityLevel.COMPLEX
            else:
                # 高成本模型适合非常复杂的任务
                self.model_selector.task_complexity_map[task_type] = ComplexityLevel.VERY_COMPLEX
        
        logger.info("Updated task complexity mapping")
    
    def generate_optimization_report(self, optimization_results: Dict[TaskType, Dict[str, Any]],
                                   save_path: Optional[str] = None) -> Dict[str, Any]:
        """
        生成优化报告
        
        Args:
            optimization_results: 优化结果
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            优化报告
        """
        # 创建报告
        report = {
            "timestamp": datetime.now().isoformat(),
            "task_models": {},
            "cost_analysis": {
                "total_cost_per_1k": 0,
                "average_cost_per_1k": 0
            },
            "quality_analysis": {
                "average_quality_score": 0,
                "average_success_rate": 0
            },
            "recommendations": []
        }
        
        # 计算总成本和平均质量
        total_cost = 0
        total_quality = 0
        total_success_rate = 0
        valid_results = 0
        
        for task_type, result in optimization_results.items():
            if "error" in result:
                continue
            
            valid_results += 1
            best_model = result["best_model"]
            model_id = best_model["model_id"]
            
            # 添加到任务模型映射
            report["task_models"][task_type.value] = {
                "model_id": model_id,
                "model_name": best_model["model_name"],
                "quality_score": best_model["quality_score"],
                "cost_score": best_model["cost_score"],
                "combined_score": best_model["combined_score"],
                "cost": best_model["cost"]
            }
            
            # 累计成本和质量
            total_cost += best_model["cost"]
            total_quality += best_model["quality_score"]
            total_success_rate += best_model["success_rate"]
            
            # 添加特定任务的建议
            if best_model["quality_score"] < 0.6:
                report["recommendations"].append({
                    "task_type": task_type.value,
                    "recommendation": f"考虑为{task_type.value}任务使用质量更高的模型，当前质量得分较低 ({best_model['quality_score']:.2f})",
                    "priority": "medium"
                })
            
            if best_model["cost"] > 0.015:
                report["recommendations"].append({
                    "task_type": task_type.value,
                    "recommendation": f"考虑为{task_type.value}任务使用成本更低的模型，当前成本较高 (${best_model['cost']:.4f}/1k tokens)",
                    "priority": "high"
                })
        
        # 计算平均值
        if valid_results > 0:
            report["cost_analysis"]["total_cost_per_1k"] = total_cost
            report["cost_analysis"]["average_cost_per_1k"] = total_cost / valid_results
            report["quality_analysis"]["average_quality_score"] = total_quality / valid_results
            report["quality_analysis"]["average_success_rate"] = total_success_rate / valid_results
        
        # 添加总体建议
        if report["cost_analysis"]["average_cost_per_1k"] > 0.01:
            report["recommendations"].append({
                "task_type": "all",
                "recommendation": "整体模型成本较高，考虑调整成本权重以降低总体成本",
                "priority": "high"
            })
        
        if report["quality_analysis"]["average_quality_score"] < 0.7:
            report["recommendations"].append({
                "task_type": "all",
                "recommendation": "整体模型质量较低，考虑调整质量权重以提高总体质量",
                "priority": "medium"
            })
        
        # 保存报告
        if save_path is None:
            save_path = os.path.join(self.output_dir, "optimization_report.json")
        
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return report
