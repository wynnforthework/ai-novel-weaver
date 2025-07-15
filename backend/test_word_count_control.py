#!/usr/bin/env python3
"""
测试字数控制功能
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.agents.content import ContentAgent
from app.services.llm_service import LLMService
import json

def test_word_count_control():
    """测试字数控制功能"""
    print("=== 测试字数控制功能 ===")
    
    # 初始化服务
    llm_service = LLMService()
    content_agent = ContentAgent(llm_service)
    
    # 测试用例
    test_cases = [
        {
            "name": "短篇测试 (500-800字)",
            "word_count_min": 500,
            "word_count_max": 800,
            "summary": "主角在森林中遇到神秘的老人，获得了一把古老的剑。",
            "context": "这是一个奇幻小说，主角是一个年轻的冒险者。"
        },
        {
            "name": "中篇测试 (1500-2000字)",
            "word_count_min": 1500,
            "word_count_max": 2000,
            "summary": "主角与邪恶巫师进行激烈的魔法战斗，最终获得胜利但付出了巨大代价。",
            "context": "主角已经获得了神秘的魔法剑，现在面临最终的挑战。"
        },
        {
            "name": "长篇测试 (3000-4000字)",
            "word_count_min": 3000,
            "word_count_max": 4000,
            "summary": "主角回到家乡，发现村庄被怪物攻击，他必须组织村民反击，同时揭开怪物出现的真相。",
            "context": "主角已经成为强大的战士，带着胜利的荣耀回到家乡。"
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- 测试 {i}: {test_case['name']} ---")
        
        try:
            # 生成内容
            response = content_agent.execute(
                summary=test_case["summary"],
                context=test_case["context"],
                language="Chinese",
                word_count_min=test_case["word_count_min"],
                word_count_max=test_case["word_count_max"],
                existing_title=None
            )
            
            # 解析响应
            generated_data = json.loads(response)
            content = generated_data.get("content", "")
            title = generated_data.get("title", "")
            
            # 计算字数
            word_count = len(content.replace(' ', '').replace('\n', '').replace('\r', ''))
            
            # 检查是否符合要求
            is_valid = test_case["word_count_min"] <= word_count <= test_case["word_count_max"]
            
            result = {
                "test_name": test_case["name"],
                "target_range": f"{test_case['word_count_min']}-{test_case['word_count_max']}",
                "actual_word_count": word_count,
                "is_valid": is_valid,
                "title": title,
                "content_preview": content[:100] + "..." if len(content) > 100 else content
            }
            
            results.append(result)
            
            print(f"标题: {title}")
            print(f"目标字数: {test_case['word_count_min']}-{test_case['word_count_max']}")
            print(f"实际字数: {word_count}")
            print(f"是否符合要求: {'✅ 是' if is_valid else '❌ 否'}")
            print(f"内容预览: {content[:50]}...")
            
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            results.append({
                "test_name": test_case["name"],
                "error": str(e),
                "is_valid": False
            })
    
    # 汇总结果
    print("\n=== 测试结果汇总 ===")
    valid_count = sum(1 for r in results if r.get("is_valid", False))
    total_count = len(results)
    
    print(f"通过测试: {valid_count}/{total_count}")
    
    for result in results:
        if result.get("is_valid", False):
            print(f"✅ {result['test_name']}: {result['actual_word_count']}字 (目标: {result['target_range']})")
        else:
            if "error" in result:
                print(f"❌ {result['test_name']}: 错误 - {result['error']}")
            else:
                print(f"❌ {result['test_name']}: {result['actual_word_count']}字 (目标: {result['target_range']})")
    
    if valid_count == total_count:
        print("\n🎉 所有测试通过！字数控制功能正常工作。")
    else:
        print(f"\n⚠️ 有 {total_count - valid_count} 个测试失败，需要进一步调整。")

def test_content_only():
    """测试只生成正文的功能"""
    print("\n=== 测试只生成正文功能 ===")
    
    llm_service = LLMService()
    content_agent = ContentAgent(llm_service)
    
    try:
        response = content_agent.execute_content_only(
            summary="主角在图书馆中发现了一本古老的魔法书，书中记载着失传已久的咒语。",
            context="主角是一个魔法学院的学生，正在寻找强大的魔法。",
            language="Chinese",
            word_count_min=2000,
            word_count_max=3000,
            title="第一章：古老的秘密"
        )
        
        generated_data = json.loads(response)
        content = generated_data.get("content", "")
        word_count = len(content.replace(' ', '').replace('\n', '').replace('\r', ''))
        
        print(f"生成的正文字数: {word_count}")
        print(f"是否符合要求 (2000-3000): {'✅ 是' if 2000 <= word_count <= 3000 else '❌ 否'}")
        print(f"内容预览: {content[:100]}...")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    test_word_count_control()
    test_content_only() 