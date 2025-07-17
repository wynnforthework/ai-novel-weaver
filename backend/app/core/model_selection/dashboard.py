"""
模型选择仪表板，用于展示整个小说创作过程中的模型选择情况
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
from ..model_selection.visualization import ModelSelectionVisualizer
from ...services.llm_service import TaskType, LLMService

logger = logging.getLogger(__name__)

class ModelSelectionDashboard:
    """
    模型选择仪表板，提供更高级的可视化和分析功能，
    用于监控和分析整个小说创作过程中的模型选择情况
    """
    
    def __init__(self, llm_service: LLMService, novel_id: int):
        """初始化仪表板"""
        self.llm_service = llm_service
        self.novel_id = novel_id
        self.model_selector = ModelSelector(llm_service)
        self.visualizer = ModelSelectionVisualizer(self.model_selector)
        
        # 创建仪表板目录
        self.dashboard_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'visualizations', f'novel_{novel_id}', 'dashboard')
        os.makedirs(self.dashboard_dir, exist_ok=True)
        
        # 初始化模型选择历史记录
        self.selection_history = []
        self.history_file = os.path.join(self.dashboard_dir, 'selection_history.json')
        self._load_history()
        
        # 初始化模型使用统计
        self.model_usage = {}
        self.task_complexity = {}
    
    def _load_history(self):
        """加载历史记录"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.selection_history = json.load(f)
                logger.info(f"Loaded {len(self.selection_history)} model selection records from history")
            except Exception as e:
                logger.error(f"Failed to load selection history: {e}")
                self.selection_history = []
        else:
            self.selection_history = []
    
    def _save_history(self):
        """保存历史记录"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.selection_history, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(self.selection_history)} model selection records to history")
        except Exception as e:
            logger.error(f"Failed to save selection history: {e}")
    
    def record_model_selection(self, task_type: TaskType, prompt: str, context: str, 
                              selected_model: str, complexity: ComplexityLevel,
                              selection_reason: Dict[str, Any], chapter_id: Optional[int] = None,
                              task_name: Optional[str] = None) -> Dict[str, Any]:
        """
        记录模型选择情况
        
        Args:
            task_type: 任务类型
            prompt: 任务提示
            context: 上下文信息
            selected_model: 选择的模型ID
            complexity: 复杂度级别
            selection_reason: 选择原因
            chapter_id: 章节ID（可选）
            task_name: 任务名称（可选）
            
        Returns:
            记录信息
        """
        # 创建记录
        record = {
            "timestamp": datetime.now().isoformat(),
            "task_type": task_type.value,
            "task_name": task_name or task_type.value,
            "chapter_id": chapter_id,
            "prompt_length": len(prompt),
            "context_length": len(context),
            "selected_model": selected_model,
            "complexity": complexity.value,
            "selection_reason": selection_reason
        }
        
        # 添加到历史记录
        self.selection_history.append(record)
        
        # 更新模型使用统计
        if selected_model not in self.model_usage:
            self.model_usage[selected_model] = 0
        self.model_usage[selected_model] += 1
        
        # 更新任务复杂度统计
        if task_type.value not in self.task_complexity:
            self.task_complexity[task_type.value] = {}
        if complexity.value not in self.task_complexity[task_type.value]:
            self.task_complexity[task_type.value][complexity.value] = 0
        self.task_complexity[task_type.value][complexity.value] += 1
        
        # 保存历史记录
        self._save_history()
        
        return record
    
    def visualize_model_usage(self, save_path: Optional[str] = None) -> str:
        """
        可视化模型使用情况
        
        Args:
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            保存的图表路径
        """
        if not self.model_usage:
            logger.warning("No model usage data available")
            return ""
        
        # 创建图表
        plt.figure(figsize=(12, 8))
        
        # 提取模型名称和使用次数
        models = list(self.model_usage.keys())
        usage_counts = list(self.model_usage.values())
        
        # 按使用次数排序
        sorted_indices = np.argsort(usage_counts)[::-1]
        models = [models[i] for i in sorted_indices]
        usage_counts = [usage_counts[i] for i in sorted_indices]
        
        # 创建水平条形图
        y_pos = np.arange(len(models))
        plt.barh(y_pos, usage_counts, align='center', alpha=0.7)
        plt.yticks(y_pos, [m.split('/')[-1] for m in models])  # 只显示模型名称，不显示提供商
        
        # 添加数值标签
        for i, v in enumerate(usage_counts):
            plt.text(v + 0.1, i, str(v), va='center')
        
        # 添加标签和标题
        plt.xlabel('使用次数')
        plt.title('模型使用统计')
        
        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.dashboard_dir, 'model_usage.png')
        
        plt.tight_layout()
        plt.savefig(save_path)
        plt.close()
        
        return save_path
    
    def visualize_task_complexity(self, save_path: Optional[str] = None) -> str:
        """
        可视化任务复杂度分布
        
        Args:
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            保存的图表路径
        """
        if not self.task_complexity:
            logger.warning("No task complexity data available")
            return ""
        
        # 创建图表
        plt.figure(figsize=(14, 10))
        
        # 准备数据
        task_types = list(self.task_complexity.keys())
        complexity_levels = ["simple", "medium", "complex", "very_complex"]
        
        # 创建分组条形图
        x = np.arange(len(task_types))
        width = 0.2
        
        # 为每个复杂度级别创建条形
        for i, level in enumerate(complexity_levels):
            counts = []
            for task in task_types:
                counts.append(self.task_complexity[task].get(level, 0))
            
            plt.bar(x + i * width - width * 1.5, counts, width, label=level)
        
        # 添加标签和图例
        plt.xlabel('任务类型')
        plt.ylabel('任务数量')
        plt.title('任务复杂度分布')
        plt.xticks(x, task_types)
        plt.legend()
        
        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.dashboard_dir, 'task_complexity.png')
        
        plt.tight_layout()
        plt.savefig(save_path)
        plt.close()
        
        return save_path
    
    def visualize_model_selection_timeline(self, save_path: Optional[str] = None) -> str:
        """
        可视化模型选择时间线
        
        Args:
            save_path: 保存路径，如果为None则使用默认路径
            
        Returns:
            保存的图表路径
        """
        if not self.selection_history:
            logger.warning("No selection history data available")
            return ""
        
        # 创建图表
        plt.figure(figsize=(15, 8))
        
        # 准备数据
        timestamps = []
        models = []
        task_types = []
        complexities = []
        
        for record in self.selection_history:
            try:
                timestamp = datetime.fromisoformat(record["timestamp"])
                timestamps.append(timestamp)
                models.append(record["selected_model"].split('/')[-1])  # 只显示模型名称，不显示提供商
                task_types.append(record["task_type"])
                complexities.append(record["complexity"])
            except (ValueError, KeyError) as e:
                logger.warning(f"Invalid record in selection history: {e}")
        
        # 创建散点图
        unique_models = list(set(models))
        model_colors = plt.cm.tab10(np.linspace(0, 1, len(unique_models)))
        model_color_map = {model: color for model, color in zip(unique_models, model_colors)}
        
        # 为每个任务类型创建子图
        unique_task_types = list(set(task_types))
        fig, axes = plt.subplots(len(unique_task_types), 1, figsize=(15, 3 * len(unique_task_types)), sharex=True)
        
        if len(unique_task_types) == 1:
            axes = [axes]  # 确保axes是列表
        
        for i, task_type in enumerate(unique_task_types):
            ax = axes[i]
            
            # 筛选当前任务类型的数据
            task_indices = [j for j, t in enumerate(task_types) if t == task_type]
            task_timestamps = [timestamps[j] for j in task_indices]
            task_models = [models[j] for j in task_indices]
            task_complexities = [complexities[j] for j in task_indices]
            
            # 为每个复杂度级别创建不同的标记
            complexity_markers = {
                "simple": "o",
                "medium": "s",
                "complex": "^",
                "very_complex": "*"
            }
            
            # 绘制散点图
            for j, (ts, model, complexity) in enumerate(zip(task_timestamps, task_models, task_complexities)):
                ax.scatter(ts, j, color=model_color_map[model], 
                          marker=complexity_markers.get(complexity, "o"),
                          s=100, label=f"{model} ({complexity})")
            
            # 添加标签
            ax.set_title(f"任务类型: {task_type}")
            ax.set_ylabel("选择序号")
            ax.grid(True, linestyle='--', alpha=0.7)
            
            # 添加y轴标签
            if task_indices:
                ax.set_yticks(range(len(task_indices)))
                ax.set_yticklabels([f"{j+1}" for j in range(len(task_indices))])
        
        # 添加x轴标签
        axes[-1].set_xlabel("时间")
        
        # 创建图例
        handles = []
        labels = []
        
        # 模型图例
        for model, color in model_color_map.items():
            handle = plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=color, markersize=10, label=model)
            handles.append(handle)
            labels.append(model)
        
        # 复杂度图例
        for complexity, marker in complexity_markers.items():
            handle = plt.Line2D([0], [0], marker=marker, color='black', markersize=10, label=complexity)
            handles.append(handle)
            labels.append(complexity)
        
        fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 0), ncol=len(handles)//2)
        
        # 调整布局
        plt.tight_layout()
        plt.subplots_adjust(bottom=0.2)
        
        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.dashboard_dir, 'selection_timeline.png')
        
        plt.savefig(save_path)
        plt.close()
        
        return save_path
    
    def generate_dashboard(self) -> Dict[str, str]:
        """
        生成完整的仪表板，包括所有可视化图表和报告
        
        Returns:
            包含各个图表路径的字典
        """
        # 生成各种可视化图表
        model_usage_chart = self.visualize_model_usage()
        task_complexity_chart = self.visualize_task_complexity()
        timeline_chart = self.visualize_model_selection_timeline()
        
        # 生成仪表板HTML
        dashboard_html = self._generate_dashboard_html(
            model_usage_chart, task_complexity_chart, timeline_chart
        )
        
        # 保存仪表板HTML
        dashboard_path = os.path.join(self.dashboard_dir, 'dashboard.html')
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(dashboard_html)
        
        # 生成仪表板摘要
        summary_path = os.path.join(self.dashboard_dir, 'dashboard_summary.json')
        summary = {
            "novel_id": self.novel_id,
            "generated_at": datetime.now().isoformat(),
            "total_selections": len(self.selection_history),
            "model_usage": self.model_usage,
            "task_complexity": self.task_complexity,
            "charts": {
                "model_usage": os.path.basename(model_usage_chart),
                "task_complexity": os.path.basename(task_complexity_chart),
                "selection_timeline": os.path.basename(timeline_chart),
                "dashboard_html": os.path.basename(dashboard_path)
            }
        }
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        return {
            "model_usage_chart": model_usage_chart,
            "task_complexity_chart": task_complexity_chart,
            "timeline_chart": timeline_chart,
            "dashboard_html": dashboard_path,
            "summary": summary_path
        }
    
    def _generate_dashboard_html(self, model_usage_chart: str, task_complexity_chart: str, 
                               timeline_chart: str) -> str:
        """
        生成仪表板HTML
        
        Args:
            model_usage_chart: 模型使用图表路径
            task_complexity_chart: 任务复杂度图表路径
            timeline_chart: 时间线图表路径
            
        Returns:
            仪表板HTML
        """
        # 获取图表的相对路径
        model_usage_rel = os.path.basename(model_usage_chart)
        task_complexity_rel = os.path.basename(task_complexity_chart)
        timeline_rel = os.path.basename(timeline_chart)
        
        # 生成HTML
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>模型选择仪表板 - 小说 {self.novel_id}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .dashboard {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
        }}
        h1, h2 {{
            color: #333;
        }}
        .chart-container {{
            margin: 20px 0;
            padding: 10px;
            background-color: white;
            border-radius: 5px;
            box-shadow: 0 0 5px rgba(0, 0, 0, 0.1);
        }}
        .chart {{
            width: 100%;
            max-width: 100%;
            height: auto;
        }}
        .stats {{
            display: flex;
            flex-wrap: wrap;
            gap: 20px;
            margin-bottom: 20px;
        }}
        .stat-card {{
            flex: 1;
            min-width: 200px;
            padding: 15px;
            background-color: #f9f9f9;
            border-radius: 5px;
            box-shadow: 0 0 5px rgba(0, 0, 0, 0.1);
        }}
        .stat-value {{
            font-size: 24px;
            font-weight: bold;
            color: #0066cc;
        }}
        .stat-label {{
            font-size: 14px;
            color: #666;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 10px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #f2f2f2;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
    </style>
</head>
<body>
    <div class="dashboard">
        <h1>模型选择仪表板</h1>
        <p>小说ID: {self.novel_id} | 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value">{len(self.selection_history)}</div>
                <div class="stat-label">总选择次数</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{len(self.model_usage)}</div>
                <div class="stat-label">使用的模型数量</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{len(self.task_complexity)}</div>
                <div class="stat-label">任务类型数量</div>
            </div>
        </div>
        
        <h2>模型使用统计</h2>
        <div class="chart-container">
            <img src="{model_usage_rel}" alt="模型使用统计" class="chart">
        </div>
        
        <h2>任务复杂度分布</h2>
        <div class="chart-container">
            <img src="{task_complexity_rel}" alt="任务复杂度分布" class="chart">
        </div>
        
        <h2>模型选择时间线</h2>
        <div class="chart-container">
            <img src="{timeline_rel}" alt="模型选择时间线" class="chart">
        </div>
        
        <h2>最近的模型选择</h2>
        <table>
            <tr>
                <th>时间</th>
                <th>任务类型</th>
                <th>选择的模型</th>
                <th>复杂度</th>
            </tr>
"""
        
        # 添加最近的10条记录
        recent_records = sorted(self.selection_history, key=lambda x: x["timestamp"], reverse=True)[:10]
        for record in recent_records:
            timestamp = datetime.fromisoformat(record["timestamp"]).strftime('%Y-%m-%d %H:%M:%S')
            html += f"""
            <tr>
                <td>{timestamp}</td>
                <td>{record["task_type"]}</td>
                <td>{record["selected_model"]}</td>
                <td>{record["complexity"]}</td>
            </tr>
"""
        
        html += """
        </table>
    </div>
</body>
</html>
"""
        
        return html
    
    def analyze_model_selection_patterns(self) -> Dict[str, Any]:
        """
        分析模型选择模式，找出规律和趋势
        
        Returns:
            分析结果
        """
        if not self.selection_history:
            return {"error": "No selection history data available"}
        
        # 分析任务类型与模型选择的关系
        task_model_map = {}
        for record in self.selection_history:
            task_type = record["task_type"]
            model = record["selected_model"]
            complexity = record["complexity"]
            
            if task_type not in task_model_map:
                task_model_map[task_type] = {}
            
            if model not in task_model_map[task_type]:
                task_model_map[task_type][model] = {"count": 0, "complexities": {}}
            
            task_model_map[task_type][model]["count"] += 1
            
            if complexity not in task_model_map[task_type][model]["complexities"]:
                task_model_map[task_type][model]["complexities"][complexity] = 0
            
            task_model_map[task_type][model]["complexities"][complexity] += 1
        
        # 找出每种任务类型最常用的模型
        most_used_models = {}
        for task_type, models in task_model_map.items():
            most_used = max(models.items(), key=lambda x: x[1]["count"])
            most_used_models[task_type] = {
                "model": most_used[0],
                "count": most_used[1]["count"],
                "percentage": most_used[1]["count"] / sum(m["count"] for m in models.values()) * 100,
                "complexities": most_used[1]["complexities"]
            }
        
        # 分析复杂度与模型选择的关系
        complexity_model_map = {}
        for record in self.selection_history:
            complexity = record["complexity"]
            model = record["selected_model"]
            
            if complexity not in complexity_model_map:
                complexity_model_map[complexity] = {}
            
            if model not in complexity_model_map[complexity]:
                complexity_model_map[complexity][model] = 0
            
            complexity_model_map[complexity][model] += 1
        
        # 找出每种复杂度级别最常用的模型
        most_used_by_complexity = {}
        for complexity, models in complexity_model_map.items():
            most_used = max(models.items(), key=lambda x: x[1])
            most_used_by_complexity[complexity] = {
                "model": most_used[0],
                "count": most_used[1],
                "percentage": most_used[1] / sum(models.values()) * 100
            }
        
        # 分析模型选择的时间趋势
        if len(self.selection_history) > 1:
            # 按时间排序
            sorted_history = sorted(self.selection_history, key=lambda x: x["timestamp"])
            
            # 分析模型使用趋势
            model_trend = {}
            window_size = min(10, len(sorted_history) // 2)  # 使用滑动窗口
            
            for i in range(len(sorted_history) - window_size + 1):
                window = sorted_history[i:i+window_size]
                window_models = {}
                
                for record in window:
                    model = record["selected_model"]
                    if model not in window_models:
                        window_models[model] = 0
                    window_models[model] += 1
                
                most_used = max(window_models.items(), key=lambda x: x[1])
                timestamp = window[-1]["timestamp"]
                
                if most_used[0] not in model_trend:
                    model_trend[most_used[0]] = []
                
                model_trend[most_used[0]].append({
                    "timestamp": timestamp,
                    "count": most_used[1],
                    "percentage": most_used[1] / window_size * 100
                })
        else:
            model_trend = {}
        
        return {
            "task_model_relationship": task_model_map,
            "most_used_models_by_task": most_used_models,
            "complexity_model_relationship": complexity_model_map,
            "most_used_models_by_complexity": most_used_by_complexity,
            "model_trend": model_trend
        }
    
    def recommend_model_adjustments(self) -> Dict[str, Any]:
        """
        根据历史数据推荐模型调整
        
        Returns:
            推荐结果
        """
        if not self.selection_history:
            return {"error": "No selection history data available"}
        
        # 分析模型选择模式
        patterns = self.analyze_model_selection_patterns()
        
        # 推荐调整
        recommendations = []
        
        # 检查任务类型与模型的匹配情况
        for task_type, data in patterns["most_used_models_by_task"].items():
            model = data["model"]
            percentage = data["percentage"]
            
            # 如果某个任务类型的模型选择过于集中，可能需要考虑更多样化
            if percentage > 90:
                recommendations.append({
                    "type": "diversity",
                    "task_type": task_type,
                    "current_model": model,
                    "recommendation": f"任务类型 {task_type} 的模型选择过于集中 ({percentage:.1f}%)，考虑尝试其他模型以获得更多样化的结果",
                    "priority": "low"
                })
            
            # 检查复杂度分布
            complexities = data["complexities"]
            if "very_complex" in complexities and complexities["very_complex"] > 0:
                # 如果有很多非常复杂的任务，但使用的不是最强大的模型
                if "gpt-3.5" in model or "haiku" in model:
                    recommendations.append({
                        "type": "upgrade",
                        "task_type": task_type,
                        "current_model": model,
                        "recommendation": f"任务类型 {task_type} 包含 {complexities.get('very_complex', 0)} 个非常复杂的任务，考虑使用更强大的模型如 Claude 3 Opus 或 GPT-4o",
                        "priority": "high"
                    })
        
        # 检查复杂度与模型的匹配情况
        for complexity, data in patterns["most_used_by_complexity"].items():
            model = data["model"]
            
            # 如果简单任务使用了高端模型，可能浪费资源
            if complexity == "simple" and ("opus" in model or "gpt-4" in model):
                recommendations.append({
                    "type": "efficiency",
                    "complexity": complexity,
                    "current_model": model,
                    "recommendation": f"简单任务主要使用 {model}，考虑使用更经济的模型如 Claude 3 Haiku 或 GPT-3.5 Turbo 以节省成本",
                    "priority": "medium"
                })
            
            # 如果复杂任务使用了入门级模型，可能影响质量
            if complexity == "very_complex" and ("gpt-3.5" in model or "haiku" in model):
                recommendations.append({
                    "type": "quality",
                    "complexity": complexity,
                    "current_model": model,
                    "recommendation": f"非常复杂的任务主要使用 {model}，考虑使用更强大的模型如 Claude 3 Opus 或 GPT-4o 以提高质量",
                    "priority": "high"
                })
        
        return {
            "recommendations": recommendations,
            "analysis": patterns
        }
