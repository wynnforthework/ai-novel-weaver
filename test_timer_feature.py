#!/usr/bin/env python3
"""
测试时间计时器功能
"""

import os
import re

def test_timer_implementation():
    """测试时间计时器实现"""
    print("⏱️ 测试时间计时器功能实现")
    
    modal_file = "frontend/app/components/AutoNovelModal.tsx"
    
    if not os.path.exists(modal_file):
        print("   ❌ AutoNovelModal.tsx 文件不存在")
        return False
    
    try:
        with open(modal_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查时间计时器相关功能
        timer_features = {
            "时间状态定义": "taskStartTime.*useState",
            "已用时间状态": "elapsedTime.*useState",
            "时间格式化函数": "formatElapsedTime.*=.*=>",
            "预计剩余时间计算": "calculateEstimatedTime.*=.*=>",
            "时间计时器效果": "useEffect.*intervalId.*setInterval",
            "任务开始时间设置": "setTaskStartTime.*startTime",
            "时间重置": "setTaskStartTime.*null",
            "已用时间显示": "已用时间.*formatElapsedTime",
            "预计剩余时间显示": "预计剩余.*calculateEstimatedTime",
            "平均速度计算": "平均速度.*elapsedTime.*progress.step",
            "完成率显示": "完成率.*getProgressPercentage"
        }
        
        all_features_present = True
        
        for feature_name, pattern in timer_features.items():
            if re.search(pattern, content, re.DOTALL):
                print(f"   ✅ {feature_name}")
            else:
                print(f"   ❌ {feature_name}")
                all_features_present = False
        
        return all_features_present
        
    except Exception as e:
        print(f"   ❌ 读取文件失败: {e}")
        return False

def test_timer_ui_elements():
    """测试时间计时器UI元素"""
    print("\n🎨 测试时间计时器UI元素")
    
    modal_file = "frontend/app/components/AutoNovelModal.tsx"
    
    try:
        with open(modal_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        ui_elements = {
            "时间信息容器": "时间信息.*div",
            "已用时间图标": "⏱️.*已用时间",
            "预计剩余图标": "⏳.*预计剩余",
            "蓝色时间样式": "text-blue-600",
            "绿色预计样式": "text-green-600",
            "详细时间统计": "详细时间统计",
            "平均速度图标": "📊.*平均速度",
            "完成率图标": "🎯.*完成率",
            "时间格式化": "padStart.*2.*0",
            "小时分钟秒格式": "hours.*minutes.*secs"
        }
        
        all_ui_present = True
        
        for element_name, pattern in ui_elements.items():
            if re.search(pattern, content, re.DOTALL):
                print(f"   ✅ {element_name}")
            else:
                print(f"   ❌ {element_name}")
                all_ui_present = False
        
        return all_ui_present
        
    except Exception as e:
        print(f"   ❌ 读取文件失败: {e}")
        return False

def test_timer_logic():
    """测试时间计时器逻辑"""
    print("\n🧮 测试时间计时器逻辑")
    
    # 模拟时间格式化函数
    def format_elapsed_time(seconds):
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes}:{secs:02d}"
    
    # 模拟预计剩余时间计算
    def calculate_estimated_time(current_progress, elapsed_seconds):
        if current_progress <= 0 or elapsed_seconds <= 0:
            return '计算中...'
        
        total_estimated_seconds = (elapsed_seconds / current_progress) * 100
        remaining_seconds = max(0, total_estimated_seconds - elapsed_seconds)
        
        if remaining_seconds < 60:
            return f"约 {int(remaining_seconds + 0.5)} 秒"
        elif remaining_seconds < 3600:
            return f"约 {int(remaining_seconds / 60 + 0.5)} 分钟"
        else:
            return f"约 {int(remaining_seconds / 3600 + 0.5)} 小时"
    
    # 测试用例
    test_cases = [
        {"seconds": 30, "expected_format": "0:30"},
        {"seconds": 90, "expected_format": "1:30"},
        {"seconds": 3661, "expected_format": "1:01:01"},
        {"seconds": 7200, "expected_format": "2:00:00"}
    ]
    
    print("   📊 时间格式化测试:")
    format_ok = True
    for case in test_cases:
        actual = format_elapsed_time(case["seconds"])
        expected = case["expected_format"]
        if actual == expected:
            print(f"     ✅ {case['seconds']}秒 → {actual}")
        else:
            print(f"     ❌ {case['seconds']}秒 → {actual} (期望: {expected})")
            format_ok = False
    
    # 测试预计剩余时间计算
    estimate_cases = [
        {"progress": 25, "elapsed": 60, "expected_contains": "分钟"},
        {"progress": 50, "elapsed": 120, "expected_contains": "分钟"},
        {"progress": 75, "elapsed": 300, "expected_contains": "分钟"},
        {"progress": 0, "elapsed": 60, "expected_contains": "计算中"}
    ]
    
    print("   ⏳ 预计剩余时间测试:")
    estimate_ok = True
    for case in estimate_cases:
        actual = calculate_estimated_time(case["progress"], case["elapsed"])
        expected_contains = case["expected_contains"]
        if expected_contains in actual:
            print(f"     ✅ 进度{case['progress']}%, 已用{case['elapsed']}秒 → {actual}")
        else:
            print(f"     ❌ 进度{case['progress']}%, 已用{case['elapsed']}秒 → {actual} (应包含: {expected_contains})")
            estimate_ok = False
    
    return format_ok and estimate_ok

def test_build_success():
    """测试构建成功"""
    print("\n🔨 测试构建成功")
    
    # 检查是否有.next目录（构建成功的标志）
    next_dir = "frontend/.next"
    if os.path.exists(next_dir):
        print("   ✅ Next.js构建目录存在")
        
        # 检查构建产物
        build_files = [
            "frontend/.next/static",
            "frontend/.next/server"
        ]
        
        build_ok = True
        for build_file in build_files:
            if os.path.exists(build_file):
                print(f"   ✅ 构建产物: {os.path.basename(build_file)}")
            else:
                print(f"   ❌ 构建产物缺失: {os.path.basename(build_file)}")
                build_ok = False
        
        return build_ok
    else:
        print("   ❌ Next.js构建目录不存在")
        return False

def main():
    """主测试函数"""
    print("🚀 开始测试时间计时器功能")
    print("=" * 60)
    
    # 测试各个方面
    implementation_ok = test_timer_implementation()
    ui_elements_ok = test_timer_ui_elements()
    logic_ok = test_timer_logic()
    build_ok = test_build_success()
    
    print("\n" + "=" * 60)
    print("📋 测试结果总结:")
    print(f"   ⏱️ 计时器实现: {'✅ 正常' if implementation_ok else '❌ 异常'}")
    print(f"   🎨 UI元素: {'✅ 正常' if ui_elements_ok else '❌ 异常'}")
    print(f"   🧮 逻辑测试: {'✅ 正常' if logic_ok else '❌ 异常'}")
    print(f"   🔨 构建成功: {'✅ 正常' if build_ok else '❌ 异常'}")
    
    all_ok = all([implementation_ok, ui_elements_ok, logic_ok, build_ok])
    
    if all_ok:
        print("\n🎉 时间计时器功能测试全部通过！")
        print("\n🌟 新增功能特性:")
        print("   ⏱️ 实时计时器 - 显示任务已执行时间")
        print("   📊 智能预估 - 基于当前进度预测剩余时间")
        print("   🎯 详细统计 - 平均速度、完成率等信息")
        print("   🎨 美观界面 - 彩色图标和清晰布局")
        print("   ⚡ 实时更新 - 每秒更新时间显示")
        
        print("\n💡 用户体验改进:")
        print("   - 用户可以清楚看到任务已经运行了多长时间")
        print("   - 基于实际进度的智能时间预估更准确")
        print("   - 详细的统计信息帮助用户了解生成速度")
        print("   - 直观的时间格式（分:秒 或 时:分:秒）")
        print("   - 任务完成后自动重置计时器")
        
        print("\n🚀 使用方法:")
        print("   1. 启动一键写小说功能")
        print("   2. 观察进度区域的时间信息:")
        print("      - ⏱️ 已用时间: 显示任务运行时长")
        print("      - ⏳ 预计剩余: 智能预估完成时间")
        print("      - 📊 平均速度: 每章平均用时")
        print("      - 🎯 完成率: 当前完成百分比")
        
    else:
        print("\n⚠️  部分测试失败，请检查相关实现")

if __name__ == "__main__":
    main()
