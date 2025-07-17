"""
模型性能比较工具，用于比较不同模型在相同任务上的表现
"""
import os
import json
import time
import logging
from typing import Dict, List, Any, Optional, Tuple
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
from ..model_selection.model_selector import ModelSelector, ComplexityLevel
from ...services.llm_service import LLMService, TaskType, ModelConfig

logger = logging.getLogger(__name__)

class ModelPerformanceAnalyzer:
    """
    模型性能比较工具，用于比较不同模型在相同任务上的表现
    """
    
    def __init__(self, llm_service: LLMService):
        """初始化性能分析器"""
        self.llm_service = llm_service
        self.output_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations', 'performance')
        os.makedirs(self.output_dir, exist_ok=True)
    
    def compare_models(self, prompt: str, context: str, task_type: TaskType, 
                      model_ids: List[str], max_tokens: int = 1000,
                      save_path: Optional[str] = None) -> Dict[str, Any]:
        """
        比较多个模型在相同任务上的表现
        
        Args:
            prompt: 任务提示
            context: 上下文信息
            task_type: 任务类型
            model_ids: 要比较的模型ID列表
            max_tokens: 最大生成token数
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            比较结果
        """
        results = {}
        
        # 获取可用模型
        available_models = self.llm_service.get_available_models()
        
        # 筛选出要比较的模型
        models_to_compare = {}
        for model_id in model_ids:
            if model_id in available_models:
                models_to_compare[model_id] = available_models[model_id]
            else:
                logger.warning(f"Model {model_id} not found in available models")
        
        if not models_to_compare:
            raise ValueError("No valid models to compare")
        
        # 为每个模型生成文本
        for model_id, model_config in models_to_compare.items():
            logger.info(f"Testing model: {model_id}")
            
            try:
                # 记录开始时间
                start_time = time.time()
                
                # 生成文本
                response = self.llm_service.generate_text(
                    prompt=prompt,
                    model=model_id,
                    max_tokens=max_tokens
                )
                
                # 记录结束时间
                end_time = time.time()
                
                # 计算生成时间
                generation_time = end_time - start_time
                
                # 计算生成的token数（简单估计）
                token_count = len(response.split()) * 1.3  # 简单估计：单词数 * 1.3
                
                # 计算生成速度（tokens/秒）
                generation_speed = token_count / generation_time if generation_time > 0 else 0
                
                # 计算成本（美元）
                cost = (token_count / 1000) * model_config.cost_per_1k_tokens
                
                # 保存结果
                results[model_id] = {
                    "response": response,
                    "generation_time": generation_time,
                    "token_count": token_count,
                    "generation_speed": generation_speed,
                    "cost": cost,
                    "model_name": model_config.name,
                    "provider": model_config.provider.value
                }
                
                logger.info(f"Model {model_id} generated {token_count:.0f} tokens in {generation_time:.2f} seconds")
                
            except Exception as e:
                logger.error(f"Error testing model {model_id}: {e}")
                results[model_id] = {
                    "error": str(e),
                    "model_name": model_config.name,
                    "provider": model_config.provider.value
                }
        
        # 保存比较结果
        comparison_result = {
            "task_info": {
                "task_type": task_type.value,
                "prompt": prompt,
                "context_length": len(context),
                "max_tokens": max_tokens,
                "timestamp": datetime.now().isoformat()
            },
            "results": results
        }
        
        # 保存结果到文件
        if save_path is None:
            save_path = os.path.join(self.output_dir, f"comparison_{int(time.time())}.json")
        
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(comparison_result, f, ensure_ascii=False, indent=2)
        
        return comparison_result
    
    def visualize_performance_comparison(self, comparison_result: Dict[str, Any],
                                       metrics: List[str] = ["generation_time", "cost"],
                                       save_path: Optional[str] = None) -> str:
        """
        可视化性能比较结果
        
        Args:
            comparison_result: 比较结果
            metrics: 要比较的指标列表
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            保存的图表路径
        """
        # 提取结果
        results = comparison_result["results"]
        task_info = comparison_result["task_info"]
        
        # 筛选出成功的结果
        successful_results = {k: v for k, v in results.items() if "error" not in v}
        
        if not successful_results:
            logger.warning("No successful results to visualize")
            return ""
        
        # 创建图表
        fig, axes = plt.subplots(len(metrics), 1, figsize=(12, 5 * len(metrics)))
        
        if len(metrics) == 1:
            axes = [axes]  # 确保axes是列表
        
        # 为每个指标创建条形图
        for i, metric in enumerate(metrics):
            ax = axes[i]
            
            # 提取指标值
            model_names = [v["model_name"] for k, v in successful_results.items()]
            metric_values = [v.get(metric, 0) for k, v in successful_results.items()]
            
            # 创建条形图
            bars = ax.bar(model_names, metric_values)
            
            # 添加数值标签
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2., height,
                       f'{height:.4f}' if metric == "cost" else f'{height:.2f}',
                       ha='center', va='bottom')
            
            # 添加标签和标题
            ax.set_xlabel('模型')
            ax.set_ylabel(self._get_metric_label(metric))
            ax.set_title(f'{self._get_metric_label(metric)}比较')
            
            # 旋转x轴标签
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # 添加总标题
        fig.suptitle(f'模型性能比较: {task_info["task_type"]}', fontsize=16)
        
        # 调整布局
        plt.tight_layout()
        plt.subplots_adjust(top=0.9)
        
        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, f"performance_comparison_{int(time.time())}.png")
        
        plt.savefig(save_path)
        plt.close()
        
        return save_path
    
    def _get_metric_label(self, metric: str) -> str:
        """获取指标标签"""
        labels = {
            "generation_time": "生成时间 (秒)",
            "token_count": "生成的token数",
            "generation_speed": "生成速度 (tokens/秒)",
            "cost": "成本 (美元)"
        }
        return labels.get(metric, metric)
    
    def run_benchmark(self, task_type: TaskType, num_samples: int = 3,
                    save_path: Optional[str] = None) -> Dict[str, Any]:
        """
        运行基准测试，比较不同模型在多个任务上的表现
        
        Args:
            task_type: 任务类型
            num_samples: 样本数量
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            基准测试结果
        """
        # 获取可用模型
        available_models = self.llm_service.get_available_models()
        
        # 获取推荐的模型
        recommended_models = self.llm_service.get_recommended_models_for_task(task_type)
        recommended_model_ids = [model.model_id for model in recommended_models]
        
        # 如果推荐的模型不足3个，添加一些常用模型
        common_models = [
            "openai/gpt-4o",
            "openai/gpt-3.5-turbo",
            "anthropic/claude-3-sonnet-20240229",
            "anthropic/claude-3-haiku-20240307",
            "google/gemini-pro-1.5"
        ]
        
        model_ids = list(set(recommended_model_ids + common_models))
        model_ids = [model_id for model_id in model_ids if model_id in available_models][:5]  # 最多5个模型
        
        # 生成测试样本
        samples = self._generate_test_samples(task_type, num_samples)
        
        # 运行基准测试
        benchmark_results = {
            "task_type": task_type.value,
            "model_ids": model_ids,
            "num_samples": num_samples,
            "timestamp": datetime.now().isoformat(),
            "samples": samples,
            "results": {}
        }
        
        # 为每个样本比较模型性能
        for i, sample in enumerate(samples):
            logger.info(f"Running benchmark for sample {i+1}/{num_samples}")
            
            # 比较模型性能
            comparison_result = self.compare_models(
                prompt=sample["prompt"],
                context=sample["context"],
                task_type=task_type,
                model_ids=model_ids,
                max_tokens=sample["max_tokens"]
            )
            
            # 保存比较结果
            benchmark_results["results"][f"sample_{i+1}"] = comparison_result
        
        # 计算平均性能
        avg_performance = self._calculate_average_performance(benchmark_results)
        benchmark_results["average_performance"] = avg_performance
        
        # 保存基准测试结果
        if save_path is None:
            save_path = os.path.join(self.output_dir, f"benchmark_{task_type.value}_{int(time.time())}.json")
        
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(benchmark_results, f, ensure_ascii=False, indent=2)
        
        return benchmark_results
    
    def _generate_test_samples(self, task_type: TaskType, num_samples: int) -> List[Dict[str, Any]]:
        """生成测试样本"""
        samples = []
        
        # 为不同任务类型生成不同的测试样本
        if task_type == TaskType.CREATIVE_WRITING:
            prompts = [
                "写一个关于太空探险的短篇故事，包含一个意外转折。",
                "描述一个神秘森林中的奇遇，主角是一个迷路的孩子。",
                "创作一个未来城市的场景描写，展现科技与人性的冲突。"
            ]
            contexts = [
                "故事背景是2150年，人类已经在火星建立了殖民地。",
                "这个森林被当地人称为'迷雾森林'，传说中迷路的人会遇到神秘生物。",
                "这座城市名为新上海，是亚洲最大的科技中心，但也存在严重的贫富差距。"
            ]
            max_tokens = 1000
        elif task_type == TaskType.PLOT_DEVELOPMENT:
            prompts = [
                "设计一个三幕结构的故事情节，主题是'救赎'。",
                "创建一个侦探小说的情节大纲，包括关键线索和转折点。",
                "为一个奇幻故事设计主要冲突和解决方案。"
            ]
            contexts = [
                "主角是一名前罪犯，试图重新融入社会。",
                "故事发生在一个小镇，一件珍贵的文物被盗。",
                "故事背景是一个魔法与科技并存的世界。"
            ]
            max_tokens = 1500
        elif task_type == TaskType.CHARACTER_DEVELOPMENT:
            prompts = [
                "创建一个复杂的反派角色，包括背景故事、动机和性格特点。",
                "设计一个经历成长的主角，描述其性格弧线。",
                "创建一对复杂关系的角色，描述他们的互动和冲突。"
            ]
            contexts = [
                "故事背景是一个后启示录世界，资源极度匮乏。",
                "故事从主角18岁开始，跨越10年时间。",
                "这两个角色曾经是朋友，但因为一次背叛而成为敌人。"
            ]
            max_tokens = 1200
        else:
            # 默认样本
            prompts = [
                "根据任务类型生成相应的内容。",
                "创建符合要求的文本。",
                "按照指定格式输出结果。"
            ]
            contexts = [
                "这是样本1的上下文。",
                "这是样本2的上下文。",
                "这是样本3的上下文。"
            ]
            max_tokens = 800
        
        # 生成样本
        for i in range(min(num_samples, len(prompts))):
            samples.append({
                "prompt": prompts[i],
                "context": contexts[i],
                "max_tokens": max_tokens
            })
        
        return samples
    
    def _calculate_average_performance(self, benchmark_results: Dict[str, Any]) -> Dict[str, Dict[str, float]]:
        """计算平均性能"""
        avg_performance = {}
        
        # 获取所有模型ID
        model_ids = benchmark_results["model_ids"]
        
        # 初始化平均性能数据结构
        for model_id in model_ids:
            avg_performance[model_id] = {
                "generation_time": 0.0,
                "token_count": 0.0,
                "generation_speed": 0.0,
                "cost": 0.0,
                "success_rate": 0.0
            }
        
        # 计算总和
        sample_results = benchmark_results["results"]
        num_samples = len(sample_results)
        
        for sample_id, comparison_result in sample_results.items():
            results = comparison_result["results"]
            
            for model_id in model_ids:
                if model_id in results and "error" not in results[model_id]:
                    result = results[model_id]
                    avg_performance[model_id]["generation_time"] += result.get("generation_time", 0)
                    avg_performance[model_id]["token_count"] += result.get("token_count", 0)
                    avg_performance[model_id]["generation_speed"] += result.get("generation_speed", 0)
                    avg_performance[model_id]["cost"] += result.get("cost", 0)
                    avg_performance[model_id]["success_rate"] += 1
        
        # 计算平均值
        for model_id in model_ids:
            success_count = avg_performance[model_id]["success_rate"]
            if success_count > 0:
                avg_performance[model_id]["generation_time"] /= success_count
                avg_performance[model_id]["token_count"] /= success_count
                avg_performance[model_id]["generation_speed"] /= success_count
                avg_performance[model_id]["cost"] /= success_count
            avg_performance[model_id]["success_rate"] = (success_count / num_samples) * 100
        
        return avg_performance
    
    def visualize_benchmark_results(self, benchmark_results: Dict[str, Any],
                                  metrics: List[str] = ["generation_time", "cost", "success_rate"],
                                  save_path: Optional[str] = None) -> str:
        """
        可视化基准测试结果
        
        Args:
            benchmark_results: 基准测试结果
            metrics: 要比较的指标列表
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            保存的图表路径
        """
        # 提取平均性能
        avg_performance = benchmark_results["average_performance"]
        task_type = benchmark_results["task_type"]
        
        if not avg_performance:
            logger.warning("No performance data to visualize")
            return ""
        
        # 创建图表
        fig, axes = plt.subplots(len(metrics), 1, figsize=(12, 5 * len(metrics)))
        
        if len(metrics) == 1:
            axes = [axes]  # 确保axes是列表
        
        # 为每个指标创建条形图
        for i, metric in enumerate(metrics):
            ax = axes[i]
            
            # 提取指标值
            model_ids = list(avg_performance.keys())
            model_names = [self.llm_service.available_models[model_id].name if model_id in self.llm_service.available_models else model_id for model_id in model_ids]
            metric_values = [perf.get(metric, 0) for perf in avg_performance.values()]
            
            # 创建条形图
            bars = ax.bar(model_names, metric_values)
            
            # 添加数值标签
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2., height,
                       f'{height:.4f}' if metric == "cost" else f'{height:.2f}',
                       ha='center', va='bottom')
            
            # 添加标签和标题
            ax.set_xlabel('模型')
            ax.set_ylabel(self._get_metric_label(metric))
            ax.set_title(f'{self._get_metric_label(metric)}比较')
            
            # 旋转x轴标签
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # 添加总标题
        fig.suptitle(f'模型基准测试结果: {task_type}', fontsize=16)
        
        # 调整布局
        plt.tight_layout()
        plt.subplots_adjust(top=0.9)
        
        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, f"benchmark_results_{task_type}_{int(time.time())}.png")
        
        plt.savefig(save_path)
        plt.close()
        
        return save_path
