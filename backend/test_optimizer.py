"""
测试模型选择优化器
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
from app.core.model_selection.optimizer import ModelSelectionOptimizer

def test_task_optimization():
    """测试任务优化功能"""
    print("=== 测试任务优化功能 ===\n")
    
    # 初始化LLM服务和优化器
    llm_service = LLMService()
    optimizer = ModelSelectionOptimizer(llm_service)
    
    # 测试场景
    task_type = TaskType.CREATIVE_WRITING
    
    # 确保可视化目录存在
    os.makedirs("backend/visualizations/optimizer", exist_ok=True)
    
    # 优化模型选择
    print(f"优化任务类型 {task_type.value} 的模型选择...")
    
    # 使用不同的质量和成本权重
    quality_weight = 0.7
    cost_weight = 0.3
    
    optimization_result = optimizer.optimize_task_model_mapping(
        task_type=task_type,
        quality_weight=quality_weight,
        cost_weight=cost_weight,
        save_path=f"backend/visualizations/optimizer/optimization_{task_type.value}.json"
    )
    
    # 打印优化结果
    print("\n优化结果:")
    best_model = optimization_result["best_model"]
    print(f"最佳模型: {best_model['model_id']} ({best_model['model_name']})")
    print(f"质量得分: {best_model['quality_score']:.2f}")
    print(f"成本得分: {best_model['cost_score']:.2f}")
    print(f"综合得分: {best_model['combined_score']:.2f}")
    print(f"生成时间: {best_model['generation_time']:.2f} 秒")
    print(f"成功率: {best_model['success_rate']:.1f}%")
    print(f"成本: ${best_model['cost']:.6f}/1k tokens")
    
    # 检查LLM服务的模型映射是否已更新
    current_model = llm_service.get_current_model_for_task(task_type)
    print(f"\n当前为任务类型 {task_type.value} 设置的模型: {current_model}")
    
    # 验证模型是否已更新
    if current_model == best_model["model_id"]:
        print("✓ 模型已成功更新")
    else:
        print("✗ 模型未更新")

def test_all_tasks_optimization():
    """测试所有任务优化功能"""
    print("\n=== 测试所有任务优化功能 ===\n")
    
    # 初始化LLM服务和优化器
    llm_service = LLMService()
    optimizer = ModelSelectionOptimizer(llm_service)
    
    # 确保可视化目录存在
    os.makedirs("backend/visualizations/optimizer", exist_ok=True)
    
    # 优化所有任务类型的模型选择
    print("优化所有任务类型的模型选择...")
    
    # 使用不同的质量和成本权重
    quality_weight = 0.6
    cost_weight = 0.4
    
    # 设置最大预算
    max_budget = 0.01  # 每1k tokens的最大成本
    
    optimization_results = optimizer.optimize_all_task_models(
        quality_weight=quality_weight,
        cost_weight=cost_weight,
        max_budget=max_budget
    )
    
    # 打印优化结果
    print("\n优化结果:")
    for task_type, result in optimization_results.items():
        if "error" in result:
            print(f"任务类型 {task_type.value}: 错误 - {result['error']}")
        else:
            best_model = result["best_model"]
            print(f"任务类型 {task_type.value}:")
            print(f"  最佳模型: {best_model['model_id']} ({best_model['model_name']})")
            print(f"  综合得分: {best_model['combined_score']:.2f}")
            print(f"  成本: ${best_model['cost']:.6f}/1k tokens")
    
    # 可视化优化结果
    chart_path = optimizer.visualize_optimization_results(
        results=optimization_results,
        save_path="backend/visualizations/optimizer/all_tasks_optimization.png"
    )
    
    print(f"\n优化结果图表已保存到: {chart_path}")
    
    # 应用优化结果到复杂度映射
    optimizer.apply_optimization_to_complexity_mapping(optimization_results)
    
    # 生成优化报告
    report = optimizer.generate_optimization_report(
        optimization_results=optimization_results,
        save_path="backend/visualizations/optimizer/optimization_report.json"
    )
    
    # 打印优化报告
    print("\n优化报告:")
    print(f"平均成本: ${report['cost_analysis']['average_cost_per_1k']:.6f}/1k tokens")
    print(f"平均质量得分: {report['quality_analysis']['average_quality_score']:.2f}")
    print(f"平均成功率: {report['quality_analysis']['average_success_rate']:.1f}%")
    
    print("\n建议:")
    for i, rec in enumerate(report["recommendations"], 1):
        print(f"{i}. [{rec['priority']}] {rec['recommendation']}")

def test_budget_constrained_optimization():
    """测试预算约束优化功能"""
    print("\n=== 测试预算约束优化功能 ===\n")
    
    # 初始化LLM服务和优化器
    llm_service = LLMService()
    optimizer = ModelSelectionOptimizer(llm_service)
    
    # 测试场景
    task_types = [
        TaskType.CREATIVE_WRITING,
        TaskType.DIALOGUE,
        TaskType.ANALYSIS
    ]
    
    # 确保可视化目录存在
    os.makedirs("backend/visualizations/optimizer/budget", exist_ok=True)
    
    # 测试不同的预算约束
    budgets = [0.02, 0.01, 0.005, 0.002]
    
    print("测试不同的预算约束...")
    
    for task_type in task_types:
        print(f"\n任务类型: {task_type.value}")
        
        for budget in budgets:
            print(f"\n  预算约束: ${budget:.4f}/1k tokens")
            
            try:
                # 优化模型选择
                optimization_result = optimizer.optimize_task_model_mapping(
                    task_type=task_type,
                    quality_weight=0.6,
                    cost_weight=0.4,
                    max_budget=budget,
                    save_path=f"backend/visualizations/optimizer/budget/optimization_{task_type.value}_budget_{budget:.4f}.json"
                )
                
                # 打印优化结果
                best_model = optimization_result["best_model"]
                print(f"    最佳模型: {best_model['model_id']} ({best_model['model_name']})")
                print(f"    成本: ${best_model['cost']:.6f}/1k tokens")
                print(f"    综合得分: {best_model['combined_score']:.2f}")
                
            except Exception as e:
                print(f"    错误: {e}")
    
    # 创建预算约束比较图表
    import matplotlib.pyplot as plt
    import numpy as np
    
    # 收集数据
    budget_data = {}
    
    for task_type in task_types:
        budget_data[task_type.value] = {"budgets": [], "models": [], "scores": [], "costs": []}
        
        for budget in budgets:
            file_path = f"backend/visualizations/optimizer/budget/optimization_{task_type.value}_budget_{budget:.4f}.json"
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    best_model = data["best_model"]
                    budget_data[task_type.value]["budgets"].append(budget)
                    budget_data[task_type.value]["models"].append(best_model["model_name"])
                    budget_data[task_type.value]["scores"].append(best_model["combined_score"])
                    budget_data[task_type.value]["costs"].append(best_model["cost"])
    
    # 创建图表
    fig, axes = plt.subplots(len(task_types), 1, figsize=(12, 5 * len(task_types)))
    
    if len(task_types) == 1:
        axes = [axes]  # 确保axes是列表
    
    for i, task_type in enumerate(task_types):
        ax = axes[i]
        data = budget_data[task_type.value]
        
        if not data["budgets"]:
            ax.text(0.5, 0.5, f"No data for {task_type.value}", ha='center', va='center')
            continue
        
        # 创建条形图
        x = np.arange(len(data["budgets"]))
        width = 0.35
        
        # 绘制得分和成本
        bars1 = ax.bar(x - width/2, data["scores"], width, label='综合得分')
        bars2 = ax.bar(x + width/2, [c/max(data["costs"]) for c in data["costs"]], width, label='相对成本')
        
        # 添加标签
        ax.set_xlabel('预算约束 ($/1k tokens)')
        ax.set_ylabel('得分')
        ax.set_title(f'预算约束对{task_type.value}任务的影响')
        ax.set_xticks(x)
        ax.set_xticklabels([f"${b:.4f}" for b in data["budgets"]])
        ax.legend()
        
        # 添加模型标签
        for j, model in enumerate(data["models"]):
            ax.annotate(model,
                       (x[j], 0.05),
                       xytext=(0, -25),
                       textcoords='offset points',
                       ha='center', va='top',
                       rotation=45)
    
    # 调整布局
    plt.tight_layout()
    
    # 保存图表
    chart_path = "backend/visualizations/optimizer/budget/budget_comparison.png"
    plt.savefig(chart_path)
    plt.close()
    
    print(f"\n预算约束比较图表已保存到: {chart_path}")

if __name__ == "__main__":
    print("=== 测试模型选择优化器 ===\n")
    
    # 测试任务优化功能
    test_task_optimization()
    
    # 测试所有任务优化功能
    test_all_tasks_optimization()
    
    # 测试预算约束优化功能
    test_budget_constrained_optimization()
    
    print("\n所有测试完成，结果已保存到 backend/visualizations/optimizer/ 目录")