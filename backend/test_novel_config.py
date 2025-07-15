#!/usr/bin/env python3
"""
测试小说配置功能
"""
import sys
sys.path.append('.')

from app.db.session import SessionLocal
from app.db.models.novel import Novel
from app.crud.novel import create_novel
from app.schemas.novel import NovelCreate

def test_novel_config():
    print("=== 测试小说配置功能 ===")
    
    db = SessionLocal()
    
    try:
        # 创建一个新小说
        novel_data = NovelCreate(
            title="测试小说",
            high_level_concept="这是一个测试小说"
        )
        
        new_novel = create_novel(db, novel_data)
        db.commit()
        
        print(f"创建的小说 ID: {new_novel.id}")
        print(f"小说标题: {new_novel.title}")
        print(f"小说配置: {new_novel.config}")
        
        # 检查配置是否包含所有必需字段
        required_fields = ["language", "word_count_min", "word_count_max", "target_word_count", "chapters_per_arc"]
        
        for field in required_fields:
            if field in new_novel.config:
                print(f"✓ {field}: {new_novel.config[field]}")
            else:
                print(f"✗ 缺少字段: {field}")
        
        # 测试获取配置
        print("\n=== 测试API端点 ===")
        import requests
        
        try:
            response = requests.get(f'http://localhost:8000/api/v1/structure/novels/{new_novel.id}/config')
            print(f"GET配置状态码: {response.status_code}")
            if response.status_code == 200:
                config = response.json()
                print(f"API返回的配置: {config}")
            else:
                print(f"API错误: {response.text}")
        except Exception as e:
            print(f"API请求失败: {e}")
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_novel_config() 