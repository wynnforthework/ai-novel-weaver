#!/usr/bin/env python3
"""
验证修复效果的测试脚本
"""
import requests
import json
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = "http://localhost:8000"

def test_chapter_creation():
    """测试章节创建功能"""
    logger.info("测试章节创建功能...")
    
    try:
        # 1. 获取小说列表
        response = requests.get(f"{BASE_URL}/api/v1/novels/debug/simple")
        if response.status_code != 200:
            logger.error("无法获取小说列表")
            return False
        
        novels = response.json()
        if not novels:
            logger.error("没有找到小说")
            return False
        
        novel = novels[0]
        logger.info(f"使用小说: {novel['title']}")
        
        # 2. 获取第一个arc
        if not novel['volumes'] or not novel['volumes'][0]['arcs']:
            logger.error("小说结构不完整")
            return False
        
        arc_id = novel['volumes'][0]['arcs'][0]['id']
        logger.info(f"使用arc ID: {arc_id}")
        
        # 3. 创建章节大纲
        chapter_data = {
            "word_count_min": 1000,
            "word_count_max": 3000
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/chapters/arcs/{arc_id}/chapters/outline",
            json=chapter_data
        )
        
        if response.status_code == 201:
            chapter = response.json()
            logger.info(f"成功创建章节: {chapter['title']}")
            return True
        else:
            logger.error(f"创建章节失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"测试章节创建时出错: {e}")
        return False

def test_auto_generation():
    """测试自动生成功能"""
    logger.info("测试自动生成功能...")
    
    try:
        # 创建一个简单的小说用于测试
        novel_data = {
            "title": "测试自动生成",
            "high_level_concept": "一个测试自动生成功能的简单故事",
            "config": {
                "language": "zh",
                "word_count_min": 800,
                "word_count_max": 1200
            }
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/novels/", json=novel_data)
        if response.status_code != 201:
            logger.error(f"创建测试小说失败: {response.status_code}")
            return False
        
        novel = response.json()
        logger.info(f"创建测试小说成功: {novel['title']}")
        
        # 测试自动生成2章
        if novel['volumes'] and novel['volumes'][0]['arcs']:
            arc_id = novel['volumes'][0]['arcs'][0]['id']
            
            # 生成第一章
            chapter_data = {"word_count_min": 800, "word_count_max": 1200}
            response = requests.post(
                f"{BASE_URL}/api/v1/chapters/arcs/{arc_id}/chapters/outline",
                json=chapter_data
            )
            
            if response.status_code == 201:
                logger.info("自动生成测试成功")
                return True
            else:
                logger.error(f"自动生成测试失败: {response.status_code}")
                return False
        
        return False
        
    except Exception as e:
        logger.error(f"测试自动生成时出错: {e}")
        return False

def test_error_handling():
    """测试错误处理"""
    logger.info("测试错误处理...")
    
    try:
        # 测试无效的arc ID
        response = requests.post(
            f"{BASE_URL}/api/v1/chapters/arcs/99999/chapters/outline",
            json={"word_count_min": 1000, "word_count_max": 3000}
        )
        
        if response.status_code == 404:
            logger.info("错误处理测试成功 - 正确返回404")
            return True
        else:
            logger.warning(f"错误处理可能有问题 - 返回状态码: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"测试错误处理时出错: {e}")
        return False

def main():
    """主测试函数"""
    logger.info("开始验证修复效果...")
    
    tests = [
        ("章节创建功能", test_chapter_creation),
        ("自动生成功能", test_auto_generation),
        ("错误处理", test_error_handling)
    ]
    
    results = []
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"测试: {test_name}")
        logger.info(f"{'='*50}")
        
        try:
            result = test_func()
            results.append((test_name, result))
            logger.info(f"测试结果: {'✅ 通过' if result else '❌ 失败'}")
        except Exception as e:
            logger.error(f"测试 {test_name} 时发生异常: {e}")
            results.append((test_name, False))
    
    # 输出总结
    logger.info(f"\n{'='*50}")
    logger.info("测试总结")
    logger.info(f"{'='*50}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        logger.info(f"{test_name}: {status}")
    
    logger.info(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        logger.info("🎉 所有测试都通过了！修复效果良好。")
    else:
        logger.warning("⚠️  部分测试失败，可能需要进一步调试。")

if __name__ == "__main__":
    main()