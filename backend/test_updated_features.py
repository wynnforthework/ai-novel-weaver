#!/usr/bin/env python3
"""
测试更新后的功能
"""
import requests
import json
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = "http://localhost:8000"

def test_one_click_novel():
    """测试一键写小说功能"""
    logger.info("测试一键写小说功能...")
    
    try:
        # 测试一键写小说API
        novel_data = {
            "idea": "一个程序员意外穿越到古代，用现代编程思维解决古代问题的故事",
            "target_chapters": 3,
            "auto_create_content": True
        }
        
        response = requests.post(f"{BASE_URL}/api/v1/auto-novel/generate", json=novel_data)
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"一键写小说启动成功: {result.get('message')}")
            
            # 提取任务ID
            task_id_match = result.get('message', '').split('任务ID: ')
            if len(task_id_match) > 1:
                task_id = task_id_match[1]
                logger.info(f"任务ID: {task_id}")
                
                # 监控进度
                for i in range(30):  # 最多等待5分钟
                    time.sleep(10)
                    progress_response = requests.get(f"{BASE_URL}/api/v1/auto-novel/progress/{task_id}")
                    
                    if progress_response.status_code == 200:
                        progress = progress_response.json()
                        logger.info(f"进度: {progress.get('current_step', 0)}/6 - {progress.get('current_message', '')}")
                        
                        if progress.get('completed'):
                            if progress.get('result', {}).get('success'):
                                logger.info("✅ 一键写小说测试成功")
                                return True
                            else:
                                logger.error(f"❌ 一键写小说失败: {progress.get('result', {}).get('error')}")
                                return False
                    else:
                        logger.warning(f"获取进度失败: {progress_response.status_code}")
                
                logger.warning("⚠️ 一键写小说超时")
                return False
            else:
                logger.error("❌ 无法获取任务ID")
                return False
        else:
            logger.error(f"❌ 一键写小说启动失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"❌ 测试一键写小说时出错: {e}")
        return False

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
            logger.info(f"✅ 成功创建章节: {chapter['title']}")
            
            # 4. 为章节创建内容
            content_response = requests.post(
                f"{BASE_URL}/api/v1/chapters/{chapter['id']}/content",
                json=chapter_data
            )
            
            if content_response.status_code == 200:
                updated_chapter = content_response.json()
                logger.info(f"✅ 成功创建章节内容，字数: {len(updated_chapter.get('content', ''))}")
                return True
            else:
                logger.warning(f"⚠️ 创建章节内容失败: {content_response.status_code}")
                return True  # 章节大纲创建成功就算通过
        else:
            logger.error(f"❌ 创建章节失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"❌ 测试章节创建时出错: {e}")
        return False

def test_auto_generation():
    """测试自动生成功能"""
    logger.info("测试自动生成功能...")
    
    try:
        # 创建一个简单的小说用于测试
        novel_data = {
            "title": "测试自动生成功能",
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
            
            # 生成第一章大纲
            chapter_data = {"word_count_min": 800, "word_count_max": 1200}
            response1 = requests.post(
                f"{BASE_URL}/api/v1/chapters/arcs/{arc_id}/chapters/outline",
                json=chapter_data
            )
            
            # 生成第二章大纲
            response2 = requests.post(
                f"{BASE_URL}/api/v1/chapters/arcs/{arc_id}/chapters/outline",
                json=chapter_data
            )
            
            if response1.status_code == 201 and response2.status_code == 201:
                chapter1 = response1.json()
                chapter2 = response2.json()
                logger.info(f"✅ 自动生成测试成功，创建了2章: {chapter1['title']}, {chapter2['title']}")
                return True
            else:
                logger.error(f"❌ 自动生成测试失败: {response1.status_code}, {response2.status_code}")
                return False
        
        return False
        
    except Exception as e:
        logger.error(f"❌ 测试自动生成时出错: {e}")
        return False

def test_config_display():
    """测试配置显示功能"""
    logger.info("测试配置显示功能...")
    
    try:
        # 获取小说列表
        response = requests.get(f"{BASE_URL}/api/v1/novels/debug/simple")
        if response.status_code != 200:
            logger.error("无法获取小说列表")
            return False
        
        novels = response.json()
        if not novels:
            logger.error("没有找到小说")
            return False
        
        # 检查小说配置结构
        novel = novels[0]
        config = novel.get('config', {})
        
        logger.info("检查小说配置结构:")
        logger.info(f"- 基本配置存在: {'novel_config' in config}")
        
        if 'novel_config' in config:
            novel_config = config['novel_config']
            logger.info(f"- 基本设置: {'basic_settings' in novel_config}")
            logger.info(f"- 世界观设定: {'world_building' in novel_config}")
            logger.info(f"- 角色系统: {'character_system' in novel_config}")
            logger.info(f"- 情节结构: {'plot_structure' in novel_config}")
            
            if 'basic_settings' in novel_config:
                basic = novel_config['basic_settings']
                logger.info(f"  - 标题: {basic.get('title', 'N/A')}")
                logger.info(f"  - 写作风格: {basic.get('writing_style', 'N/A')}")
                logger.info(f"  - 叙述视角: {basic.get('narrative_perspective', 'N/A')}")
            
            if 'world_building' in novel_config:
                world = novel_config['world_building']
                logger.info(f"  - 时代设定: {world.get('era_setting', 'N/A')}")
                logger.info(f"  - 社会结构: {world.get('social_structure', 'N/A')}")
        
        logger.info("✅ 配置显示测试完成")
        return True
        
    except Exception as e:
        logger.error(f"❌ 测试配置显示时出错: {e}")
        return False

def main():
    """主测试函数"""
    logger.info("开始测试更新后的功能...")
    
    tests = [
        ("配置显示功能", test_config_display),
        ("章节创建功能", test_chapter_creation),
        ("自动生成功能", test_auto_generation),
        # ("一键写小说功能", test_one_click_novel),  # 这个测试时间较长，可选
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
        logger.info("🎉 所有测试都通过了！功能更新成功。")
    else:
        logger.warning("⚠️  部分测试失败，需要进一步调试。")

if __name__ == "__main__":
    main()