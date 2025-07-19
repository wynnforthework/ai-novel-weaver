#!/usr/bin/env python3
"""
生成Tauri应用所需的图标文件
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, output_path):
    """创建指定尺寸的图标"""
    # 创建一个蓝色背景的图像
    img = Image.new('RGBA', (size, size), (59, 130, 246, 255))  # 蓝色背景
    draw = ImageDraw.Draw(img)
    
    # 绘制一个简单的书本图标
    # 外框
    margin = size // 8
    draw.rectangle([margin, margin, size-margin, size-margin], 
                  outline=(255, 255, 255, 255), width=max(1, size//32))
    
    # 书页线条
    for i in range(3):
        y = margin + (size - 2*margin) * (i + 1) // 4
        draw.line([margin + size//8, y, size - margin - size//8, y], 
                 fill=(255, 255, 255, 200), width=max(1, size//64))
    
    # 保存图标
    img.save(output_path)
    print(f"Created icon: {output_path}")

def main():
    """主函数"""
    try:
        # 检查PIL是否可用
        from PIL import Image, ImageDraw
    except ImportError:
        print("PIL (Pillow) not found. Installing...")
        import subprocess
        subprocess.run(["pip", "install", "Pillow"], check=True)
        from PIL import Image, ImageDraw
    
    icons_dir = "icons"
    os.makedirs(icons_dir, exist_ok=True)
    
    # 创建不同尺寸的图标
    sizes = [
        (32, "32x32.png"),
        (128, "128x128.png"),
        (128, "128x128@2x.png"),  # 高分辨率版本
        (256, "icon.png"),       # 通用图标
    ]
    
    for size, filename in sizes:
        create_icon(size, os.path.join(icons_dir, filename))
    
    # 创建ICO文件 (Windows)
    try:
        img = Image.new('RGBA', (256, 256), (59, 130, 246, 255))
        draw = ImageDraw.Draw(img)
        
        # 绘制图标
        margin = 32
        draw.rectangle([margin, margin, 256-margin, 256-margin], 
                      outline=(255, 255, 255, 255), width=4)
        
        for i in range(3):
            y = margin + (256 - 2*margin) * (i + 1) // 4
            draw.line([margin + 32, y, 256 - margin - 32, y], 
                     fill=(255, 255, 255, 200), width=3)
        
        img.save(os.path.join(icons_dir, "icon.ico"), format='ICO', sizes=[(256, 256)])
        print("Created icon: icons/icon.ico")
    except Exception as e:
        print(f"Warning: Could not create ICO file: {e}")
    
    # 创建ICNS文件 (macOS) - 简化版本
    try:
        img = Image.new('RGBA', (512, 512), (59, 130, 246, 255))
        draw = ImageDraw.Draw(img)
        
        margin = 64
        draw.rectangle([margin, margin, 512-margin, 512-margin], 
                      outline=(255, 255, 255, 255), width=8)
        
        for i in range(3):
            y = margin + (512 - 2*margin) * (i + 1) // 4
            draw.line([margin + 64, y, 512 - margin - 64, y], 
                     fill=(255, 255, 255, 200), width=6)
        
        img.save(os.path.join(icons_dir, "icon.icns"))
        print("Created icon: icons/icon.icns")
    except Exception as e:
        print(f"Warning: Could not create ICNS file: {e}")
    
    print("\n✅ 图标生成完成！")
    print("现在可以运行 Tauri 构建了。")

if __name__ == "__main__":
    main()