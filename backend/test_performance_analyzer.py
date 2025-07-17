"""
测试模型性能比较工具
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
from app.core.model_selection.performance_analyzer import ModelPerformanceAnalyzer

def test_model_comparison():
    """测试模型比较功能"""
    print("=== 测试模型比较功能 ===\n")
    
    # 初始化LLM服务和性能分析器
    llm_service = LLMService()
    analyzer = ModelPerformanceAnalyzer(llm_service)
    
    # 测试场景
    prompt = "写一个关于太空探险的短篇故事，包含一个意外转折。"
    context = "故事背景是2150年，人类已经在火星建立了殖民地。"
    task_type = TaskType.CREATIVE_WRITING
    
    # 要比较的模型
    model_ids = [
        "openai/gpt-4o",
        "openai/gpt-3.5-turbo",
        "anthropic/claude-3-haiku-20240307"
    ]
    
    # 确保可视化目录存在
    os.makedirs("backend/visualizations/performance", exist_ok=True)
    
    # 比较模型性能
    print(f"比较模型性能: {', '.join(model_ids)}")
    comparison_result = analyzer.compare_models(
        prompt=prompt,
        context=context,
        task_type=task_type,
        model_ids=model_ids,
        max_tokens=500,
        save_path="backend/visualizations/performance/comparison_test.json"
    )
    
    # 打印比较结果
    print("\n比较结果:")
    for model_id, result in comparison_result["results"].items():
        if "error" in result:
            print(f"- {model_id}: 错误 - {result['error']}")
        else:
            print(f"- {model_id} ({result['model_name']}):")
            print(f"  生成时间: {result['generation_time']:.2f} 秒")
            print(f"  生成的token数: {result['token_count']:.0f}")
            print(f"  生成速度: {result['generation_speed']:.2f} tokens/秒")
            print(f"  成本: ${result['cost']:.6f}")
            print(f"  响应预览: {result['response'][:100]}...")
    
    # 可视化比较结果
    chart_path = analyzer.visualize_performance_comparison(
        comparison_result=comparison_result,
        metrics=["generation_time", "cost"],
        save_path="backend/visualizations/performance/comparison_chart.png"
    )
    
    print(f"\n比较图表已保存到: {chart_path}")

def test_benchmark():
    """测试基准测试功能"""
    print("\n=== 测试基准测试功能 ===\n")
    
    # 初始化LLM服务和性能分析器
    llm_service = LLMService()
    analyzer = ModelPerformanceAnalyzer(llm_service)
    
    # 测试场景
    task_types = [
        TaskType.CREATIVE_WRITING,
        TaskType.CHARACTER_DEVELOPMENT
    ]
    
    # 确保可视化目录存在
    os.makedirs("backend/visualizations/performance", exist_ok=True)
    
    # 运行基准测试
    for task_type in task_types:
        print(f"\n运行基准测试: {task_type.value}")
        
        benchmark_results = analyzer.run_benchmark(
            task_type=task_type,
            num_samples=2,  # 使用较少的样本以加快测试速度
            save_path=f"backend/visualizations/performance/benchmark_{task_type.value}.json"
        )
        
        # 打印基准测试结果
        print(f"\n基准测试结果 ({task_type.value}):")
        avg_performance = benchmark_results["average_performance"]
        for model_id, perf in avg_performance.items():
            print(f"- {model_id}:")
            print(f"  平均生成时间: {perf['generation_time']:.2f} 秒")
            print(f"  平均token数: {perf['token_count']:.0f}")
            print(f"  平均生成速度: {perf['generation_speed']:.2f} tokens/秒")
            print(f"  平均成本: ${perf['cost']:.6f}")
            print(f"  成功率: {perf['success_rate']:.1f}%")
        
        # 可视化基准测试结果
        chart_path = analyzer.visualize_benchmark_results(
            benchmark_results=benchmark_results,
            metrics=["generation_time", "cost", "success_rate"],
            save_path=f"backend/visualizations/performance/benchmark_chart_{task_type.value}.png"
        )
        
        print(f"\n基准测试图表已保存到: {chart_path}")

def test_cost_efficiency_analysis():
    """测试成本效益分析功能"""
    print("\n=== 测试成本效益分析功能 ===\n")
    
    # 初始化LLM服务和性能分析器
    llm_service = LLMService()
    analyzer = ModelPerformanceAnalyzer(llm_service)
    
    # 测试场景
    prompt = "为一个科幻小说创建一个复杂的反派角色，包括背景故事、动机、性格特点和成长弧线。"
    context = "这个角色生活在一个资源匮乏的未来世界，曾经是一名科学家，但因为一次事故失去了家人。"
    task_type = TaskType.CHARACTER_DEVELOPMENT
    
    # 要比较的模型
    model_ids = [
        "openai/gpt-4o",
        "openai/gpt-3.5-turbo",
        "anthropic/claude-3-sonnet-20240229",
        "anthropic/claude-3-haiku-20240307"
    ]
    
    # 确保可视化目录存在
    os.makedirs("backend/visualizations/performance", exist_ok=True)
    
    # 比较模型性能
    print(f"比较模型成本效益: {', '.join(model_ids)}")
    comparison_result = analyzer.compare_models(
        prompt=prompt,
        context=context,
        task_type=task_type,
        model_ids=model_ids,
        max_tokens=800,
        save_path="backend/visualizations/performance/cost_efficiency_test.json"
    )
    
    # 计算成本效益比（每美元生成的token数）
    print("\n成本效益分析:")
    for model_id, result in comparison_result["results"].items():
        if "error" not in result:
            tokens_per_dollar = result["token_count"] / result["cost"] if result["cost"] > 0 else float('inf')
            result["tokens_per_dollar"] = tokens_per_dollar
            print(f"- {model_id} ({result['model_name']}):")
            print(f"  成本: ${result['cost']:.6f}")
            print(f"  生成的token数: {result['token_count']:.0f}")
            print(f"  成本效益比: {tokens_per_dollar:.2f} tokens/$")
    
    # 保存更新后的比较结果
    with open("backend/visualizations/performance/cost_efficiency_test.json", 'w', encoding='utf-8') as f:
        json.dump(comparison_result, f, ensure_ascii=False, indent=2)
    
    # 可视化成本效益比
    # 创建自定义图表
    import matplotlib.pyplot as plt
    import numpy as np
    
    plt.figure(figsize=(12, 6))
    
    # 提取数据
    models = []
    tokens_per_dollar = []
    costs = []
    
    for model_id, result in comparison_result["results"].items():
        if "error" not in result:
            models.append(result["model_name"])
            tokens_per_dollar.append(result.get("tokens_per_dollar", 0))
            costs.append(result["cost"])
    
    # 创建条形图
    x = np.arange(len(models))
    width = 0.35
    
    fig, ax1 = plt.subplots(figsize=(12, 6))
    
    # 成本效益比（主y轴）
    bars1 = ax1.bar(x - width/2, tokens_per_dollar, width, label='成本效益比 (tokens/$)')
    ax1.set_ylabel('成本效益比 (tokens/$)')
    
    # 成本（次y轴）
    ax2 = ax1.twinx()
    bars2 = ax2.bar(x + width/2, costs, width, color='orange', label='成本 ($)')
    ax2.set_ylabel('成本 ($)')
    
    # 添加标签和图例
    ax1.set_xlabel('模型')
    ax1.set_title('模型成本效益比较')
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, rotation=45, ha='right')
    
    # 添加数值标签
    for bar in bars1:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
               f'{height:.0f}',
               ha='center', va='bottom')
    
    for bar in bars2:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
               f'${height:.4f}',
               ha='center', va='bottom')
    
    # 添加图例
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
    
    plt.tight_layout()
    chart_path = "backend/visualizations/performance/cost_efficiency_chart.png"
    plt.savefig(chart_path)
    plt.close()
    
    print(f"\n成本效益图表已保存到: {chart_path}")

if __name__ == "__main__":
    print("=== 测试模型性能比较工具 ===\n")
    
    # 测试模型比较功能
    test_model_comparison()
    
    # 测试基准测试功能
    test_benchmark()
    
    # 测试成本效益分析功能
    test_cost_efficiency_analysis()
    
    print("\n所有测试完成，结果已保存到 backend/visualizations/performance/ 目录")