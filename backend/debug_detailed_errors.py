#!/usr/bin/env python3
"""
详细调试可视化错误
"""
import os
import sys
import traceback

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.visualization.novel_visualizer import NovelVisualizer

def debug_detailed_errors():
    """详细调试可视化错误"""
    novel_id = 9
    
    viz_types = ["timeline", "character_arcs"]
    
    print("=== 详细调试可视化错误 ===\n")
    
    for viz_type in viz_types:
        print(f"测试 {viz_type}...")
        
        try:
            # 创建可视化器
            visualizer = NovelVisualizer(novel_id, config={'output_base_dir': 'visualizations'})
            
            # 尝试生成可视化
            result = visualizer.generate(viz_type, options={
                "output_format": "png",
                "width": 800,
                "height": 600
            })
            
            print(f"✅ {viz_type} 生成成功")
            
        except Exception as e:
            print(f"❌ {viz_type} 生成失败:")
            print(f"错误: {e}")
            print("详细错误信息:")
            traceback.print_exc()
            
        print("-" * 50)

if __name__ == "__main__":
    debug_detailed_errors()