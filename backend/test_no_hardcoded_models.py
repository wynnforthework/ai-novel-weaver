#!/usr/bin/env python3
"""
测试是否还有硬编码的模型调用
"""
import sys
import os
import re
import glob

def test_no_hardcoded_models():
    """测试是否还有硬编码的模型调用"""
    print("=== 检查硬编码模型调用 ===")
    
    # 要检查的文件模式
    patterns = [
        "backend/app/**/*.py",
        "backend/app/*.py"
    ]
    
    # 硬编码模型的正则表达式
    hardcoded_patterns = [
        r'model\s*=\s*["\']openai/gpt-4o["\']',
        r'model\s*=\s*["\']anthropic/claude-3-opus["\']',
        r'model\s*=\s*["\']anthropic/claude-3-sonnet["\']',
        r'model\s*=\s*["\']google/gemini["\']',
        r'generate_text\([^)]*model\s*=\s*["\'][^"\']*["\']'
    ]
    
    found_issues = []
    
    # 收集所有Python文件
    all_files = []
    for pattern in patterns:
        all_files.extend(glob.glob(pattern, recursive=True))
    
    print(f"检查 {len(all_files)} 个Python文件...")
    
    for file_path in all_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                
                for line_num, line in enumerate(lines, 1):
                    for pattern in hardcoded_patterns:
                        if re.search(pattern, line):
                            # 排除一些合法的情况
                            if any(exclude in line for exclude in [
                                'model=model_id',  # 使用变量
                                'model_id=',       # 定义变量
                                '# ',              # 注释
                                'ModelConfig(',    # 模型配置定义
                                'available_models', # 可用模型列表
                                'common_models',   # 常用模型列表
                                'recommended_models' # 推荐模型列表
                            ]):
                                continue
                                
                            found_issues.append({
                                'file': file_path,
                                'line': line_num,
                                'content': line.strip(),
                                'pattern': pattern
                            })
                            
        except Exception as e:
            print(f"  ⚠️ 无法读取文件 {file_path}: {e}")
    
    # 报告结果
    if found_issues:
        print(f"\n❌ 发现 {len(found_issues)} 个硬编码模型调用:")
        for issue in found_issues:
            print(f"  文件: {issue['file']}")
            print(f"  行号: {issue['line']}")
            print(f"  内容: {issue['content']}")
            print(f"  匹配模式: {issue['pattern']}")
            print()
    else:
        print("\n✅ 没有发现硬编码模型调用!")
    
    # 特别检查generate_text调用
    print("\n=== 检查generate_text调用 ===")
    generate_text_calls = []
    
    for file_path in all_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                
                for line_num, line in enumerate(lines, 1):
                    if 'generate_text(' in line and 'model=' in line:
                        # 检查是否是硬编码的模型
                        if re.search(r'model\s*=\s*["\'][^"\']+["\']', line):
                            # 排除使用变量的情况
                            if not any(var in line for var in ['model_id', 'selected_model', 'current_model']):
                                generate_text_calls.append({
                                    'file': file_path,
                                    'line': line_num,
                                    'content': line.strip()
                                })
                                
        except Exception as e:
            continue
    
    if generate_text_calls:
        print(f"❌ 发现 {len(generate_text_calls)} 个可疑的generate_text调用:")
        for call in generate_text_calls:
            print(f"  文件: {call['file']}")
            print(f"  行号: {call['line']}")
            print(f"  内容: {call['content']}")
            print()
    else:
        print("✅ 所有generate_text调用都正确使用变量!")
    
    print("\n=== 检查完成 ===")
    
    if not found_issues and not generate_text_calls:
        print("🎉 所有硬编码模型调用都已清除!")
        return True
    else:
        print("⚠️ 仍有硬编码模型调用需要修复")
        return False

if __name__ == "__main__":
    test_no_hardcoded_models()
