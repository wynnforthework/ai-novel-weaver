"""
测试集成的AI小说创作管道
"""
import os
import sys
import json
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine
from app.db.models.novel import Novel as NovelORM
from app.services.chapter_service import auto_create_novel_section, analyze_novel_quality
from app.core.orchestrator.agent_coordinator import AgentCoordinator
from app.services.llm_service import LLMService

def test_auto_create_novel_section():
    """测试自动创建小说部分"""
    db = SessionLocal()
    try:
        # 获取第一个小说
        novel = db.query(NovelORM).first()
        if not novel:
            print("No novels found in database. Please create a novel first.")
            return
        
        print(f"Testing auto_create_novel_section for novel: {novel.title}")
        
        # 自动创建小说部分
        result = auto_create_novel_section(db, novel.id, novel.high_level_concept, chapter_count=1)
        
        print(f"Decision: {result['decision']}")
        print(f"Created volumes: {len(result['volumes'])}")
        print(f"Created arcs: {len(result['arcs'])}")
        print(f"Created chapters: {len(result['chapters'])}")
        
        if result['chapters']:
            chapter = result['chapters'][0]
            print(f"\nChapter title: {chapter.title}")
            print(f"Chapter summary: {chapter.summary}")
            print(f"Chapter content (first 200 chars): {chapter.content[:200]}...")
        
    finally:
        db.close()

def test_analyze_novel_quality():
    """测试分析小说质量"""
    db = SessionLocal()
    try:
        # 获取第一个小说
        novel = db.query(NovelORM).first()
        if not novel:
            print("No novels found in database. Please create a novel first.")
            return
        
        print(f"Testing analyze_novel_quality for novel: {novel.title}")
        
        # 分析小说质量
        result = analyze_novel_quality(db, novel.id)
        
        print(f"Analysis result:")
        for aspect, analysis in result.get('analysis', {}).items():
            print(f"\n{aspect}:")
            print(f"{analysis[:200]}...")
        
        print(f"\nImprovement areas: {len(result.get('improvement_areas', []))}")
        for area in result.get('improvement_areas', [])[:3]:  # 只显示前3个
            print(f"- {area['aspect']} (Priority: {area['priority']})")
        
    finally:
        db.close()

def test_agent_coordinator():
    """测试智能体协调器"""
    # 初始化LLM服务和协调器
    llm_service = LLMService()
    coordinator = AgentCoordinator(llm_service, novel_id=1)  # 假设novel_id=1
    
    # 测试初始化小说
    concept = "一个年轻人发现自己拥有了穿越不同平行世界的能力，但每次穿越都会带来意想不到的后果。"
    initial_config = {
        "language": "Chinese",
        "target_word_count": 500000,
        "chapters_per_arc": 5,
        "word_count_min": 1000,
        "word_count_max": 3000
    }
    
    print("Testing initialize_novel...")
    result = coordinator.initialize_novel(concept, initial_config)
    
    print(f"Initialization status: {result['status']}")
    print(f"Blueprint (first 300 chars): {result['blueprint'][:300]}...")

if __name__ == "__main__":
    print("=== Testing Integrated AI Novel Creation Pipeline ===\n")
    
    # 测试智能体协调器
    print("\n=== Testing Agent Coordinator ===\n")
    test_agent_coordinator()
    
    # 测试自动创建小说部分
    print("\n=== Testing Auto Create Novel Section ===\n")
    test_auto_create_novel_section()
    
    # 测试分析小说质量
    print("\n=== Testing Novel Quality Analysis ===\n")
    test_analyze_novel_quality()
    
    print("\n=== All tests completed ===")