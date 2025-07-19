#!/usr/bin/env python3
"""
小说功能测试脚本
测试"新建章节"、"自动生成"和"一键写小说"功能
"""

import requests
import json
import time
import sys
from typing import Dict, Any, Optional

# API基础URL
BASE_URL = "http://127.0.0.1:8000/api/v1"

class NovelTester:
    def __init__(self):
        self.session = requests.Session()
        self.test_novel_id = None
        
    def log(self, message: str, level: str = "INFO"):
        """日志输出"""
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
        
    def test_connection(self) -> bool:
        """测试API连接"""
        try:
            # 先测试根路径
            root_response = self.session.get("http://127.0.0.1:8000/")
            self.log(f"根路径响应: {root_response.status_code}")
            
            # 测试简化的novels端点
            simple_response = self.session.get(f"{BASE_URL}/novels/debug/simple")
            if simple_response.status_code == 200:
                self.log("简化API连接成功")
                return True
            else:
                self.log(f"简化API失败: {simple_response.status_code} - {simple_response.text}", "ERROR")
                
                # 再测试标准API路径
                response = self.session.get(f"{BASE_URL}/novels/")
                if response.status_code == 200:
                    self.log("标准API连接成功")
                    return True
                else:
                    self.log(f"标准API连接失败: {response.status_code} - {response.text}", "ERROR")
                    return False
        except Exception as e:
            self.log(f"API连接异常: {e}", "ERROR")
            return False
    
    def create_test_novel(self) -> Optional[int]:
        """创建测试小说"""
        self.log("创建测试小说...")
        
        novel_data = {
            "title": "测试小说 - 自动化测试",
            "high_level_concept": "这是一个用于测试小说功能的测试小说，包含科幻、冒险和成长元素。",
            "config": {
                "language": "zh",
                "word_count_min": 800,
                "word_count_max": 1200
            }
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/novels/", json=novel_data)
            if response.status_code == 201:
                novel = response.json()
                self.test_novel_id = novel["id"]
                self.log(f"测试小说创建成功，ID: {self.test_novel_id}")
                return self.test_novel_id
            else:
                self.log(f"创建小说失败: {response.status_code} - {response.text}", "ERROR")
                return None
        except Exception as e:
            self.log(f"创建小说异常: {e}", "ERROR")
            return None
    
    def get_novel_structure(self, novel_id: int) -> Optional[Dict[str, Any]]:
        """获取小说结构"""
        try:
            response = self.session.get(f"{BASE_URL}/novels/{novel_id}")
            if response.status_code == 200:
                return response.json()
            else:
                self.log(f"获取小说结构失败: {response.status_code}", "ERROR")
                return None
        except Exception as e:
            self.log(f"获取小说结构异常: {e}", "ERROR")
            return None
    
    def test_create_chapter(self, arc_id: int) -> bool:
        """测试新建章节功能"""
        self.log(f"测试新建章节功能，Arc ID: {arc_id}")
        
        config = {
            "word_count_min": 800,
            "word_count_max": 1200
        }
        
        try:
            # 测试创建章节大纲
            response = self.session.post(
                f"{BASE_URL}/chapters/arcs/{arc_id}/chapters/outline",
                json=config
            )
            
            if response.status_code == 201:
                chapter = response.json()
                chapter_id = chapter["id"]
                self.log(f"章节大纲创建成功，ID: {chapter_id}, 标题: {chapter.get('title', '无标题')}")
                
                # 测试创建章节内容
                content_response = self.session.post(
                    f"{BASE_URL}/chapters/{chapter_id}/content",
                    json=config
                )
                
                if content_response.status_code == 200:
                    updated_chapter = content_response.json()
                    content_length = len(updated_chapter.get("content", ""))
                    self.log(f"章节内容创建成功，内容长度: {content_length} 字符")
                    return True
                else:
                    self.log(f"创建章节内容失败: {content_response.status_code} - {content_response.text}", "ERROR")
                    return False
            else:
                self.log(f"创建章节大纲失败: {response.status_code} - {response.text}", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"新建章节测试异常: {e}", "ERROR")
            return False
    
    def test_auto_generation(self, novel_id: int) -> bool:
        """测试自动生成功能"""
        self.log("测试自动生成功能...")
        
        # 获取小说结构以找到可用的arc
        novel = self.get_novel_structure(novel_id)
        if not novel or not novel.get("volumes"):
            self.log("无法获取小说结构或没有卷", "ERROR")
            return False
        
        # 找到第一个arc
        first_volume = novel["volumes"][0]
        if not first_volume.get("arcs"):
            self.log("没有找到可用的故事线", "ERROR")
            return False
        
        first_arc = first_volume["arcs"][0]
        arc_id = first_arc["id"]
        
        # 测试批量创建章节（模拟自动生成）
        success_count = 0
        target_count = 3
        
        for i in range(target_count):
            self.log(f"自动生成第 {i+1}/{target_count} 章...")
            
            if self.test_create_chapter(arc_id):
                success_count += 1
                # 添加延迟避免过快请求
                time.sleep(2)
            else:
                self.log(f"第 {i+1} 章生成失败", "ERROR")
        
        self.log(f"自动生成完成，成功: {success_count}/{target_count}")
        return success_count > 0
    
    def test_one_click_novel(self) -> bool:
        """测试一键写小说功能"""
        self.log("测试一键写小说功能...")
        
        # 一键写小说实际上是创建小说+自动生成的组合
        novel_id = self.create_test_novel()
        if not novel_id:
            return False
        
        # 等待小说初始化完成
        time.sleep(3)
        
        # 执行自动生成
        return self.test_auto_generation(novel_id)
    
    def test_task_system(self) -> bool:
        """测试任务系统"""
        self.log("测试任务系统...")
        
        try:
            # 获取任务列表
            response = self.session.get(f"{BASE_URL}/tasks/")
            if response.status_code == 200:
                tasks = response.json()
                self.log(f"获取任务列表成功，当前任务数: {len(tasks.get('tasks', []))}")
                return True
            else:
                self.log(f"获取任务列表失败: {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"测试任务系统异常: {e}", "ERROR")
            return False
    
    def cleanup(self):
        """清理测试数据"""
        if self.test_novel_id:
            self.log(f"清理测试小说 ID: {self.test_novel_id}")
            try:
                response = self.session.delete(f"{BASE_URL}/novels/{self.test_novel_id}")
                if response.status_code == 204:
                    self.log("测试数据清理成功")
                else:
                    self.log(f"清理测试数据失败: {response.status_code}", "WARN")
            except Exception as e:
                self.log(f"清理测试数据异常: {e}", "WARN")
    
    def run_all_tests(self):
        """运行所有测试"""
        self.log("开始运行小说功能测试...")
        
        # 测试连接
        if not self.test_connection():
            self.log("API连接失败，终止测试", "ERROR")
            return False
        
        test_results = {}
        
        try:
            # 测试1: 新建章节
            self.log("\n=== 测试1: 新建章节功能 ===")
            novel_id = self.create_test_novel()
            if novel_id:
                novel = self.get_novel_structure(novel_id)
                if novel and novel.get("volumes") and novel["volumes"][0].get("arcs"):
                    arc_id = novel["volumes"][0]["arcs"][0]["id"]
                    test_results["create_chapter"] = self.test_create_chapter(arc_id)
                else:
                    test_results["create_chapter"] = False
                    self.log("无法获取Arc ID", "ERROR")
            else:
                test_results["create_chapter"] = False
            
            # 测试2: 自动生成
            self.log("\n=== 测试2: 自动生成功能 ===")
            if novel_id:
                test_results["auto_generation"] = self.test_auto_generation(novel_id)
            else:
                test_results["auto_generation"] = False
            
            # 测试3: 一键写小说
            self.log("\n=== 测试3: 一键写小说功能 ===")
            test_results["one_click_novel"] = self.test_one_click_novel()
            
            # 测试4: 任务系统
            self.log("\n=== 测试4: 任务系统 ===")
            test_results["task_system"] = self.test_task_system()
            
        finally:
            # 清理测试数据
            self.cleanup()
        
        # 输出测试结果
        self.log("\n=== 测试结果汇总 ===")
        for test_name, result in test_results.items():
            status = "✅ 通过" if result else "❌ 失败"
            self.log(f"{test_name}: {status}")
        
        passed_count = sum(test_results.values())
        total_count = len(test_results)
        self.log(f"\n总体结果: {passed_count}/{total_count} 测试通过")
        
        return passed_count == total_count

def main():
    """主函数"""
    print("小说功能自动化测试脚本")
    print("=" * 50)
    
    tester = NovelTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 所有测试通过！")
        sys.exit(0)
    else:
        print("\n⚠️  部分测试失败，请检查日志")
        sys.exit(1)

if __name__ == "__main__":
    main()