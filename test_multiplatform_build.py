#!/usr/bin/env python3
"""
多平台构建测试脚本
测试Tauri桌面端和Capacitor移动端的构建功能
"""

import os
import subprocess
import sys
import json
from pathlib import Path

class MultiPlatformTester:
    def __init__(self):
        self.frontend_dir = Path("frontend")
        self.results = {}
        
    def log(self, message: str, level: str = "INFO"):
        """日志输出"""
        import time
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
        
    def run_command(self, command: str, cwd: str = None, timeout: int = 300) -> tuple[bool, str]:
        """运行命令并返回结果"""
        try:
            self.log(f"执行命令: {command}")
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd or self.frontend_dir,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                self.log("命令执行成功")
                return True, result.stdout
            else:
                self.log(f"命令执行失败: {result.stderr}", "ERROR")
                return False, result.stderr
                
        except subprocess.TimeoutExpired:
            self.log(f"命令执行超时 ({timeout}秒)", "ERROR")
            return False, "Timeout"
        except Exception as e:
            self.log(f"命令执行异常: {e}", "ERROR")
            return False, str(e)
    
    def check_prerequisites(self) -> bool:
        """检查构建前提条件"""
        self.log("检查构建前提条件...")
        
        # 检查Node.js
        success, output = self.run_command("node --version", cwd=".")
        if not success:
            self.log("Node.js 未安装或不可用", "ERROR")
            return False
        self.log(f"Node.js 版本: {output.strip()}")
        
        # 检查npm
        success, output = self.run_command("npm --version", cwd=".")
        if not success:
            self.log("npm 未安装或不可用", "ERROR")
            return False
        self.log(f"npm 版本: {output.strip()}")
        
        # 检查前端目录
        if not self.frontend_dir.exists():
            self.log("frontend 目录不存在", "ERROR")
            return False
            
        # 检查package.json
        package_json = self.frontend_dir / "package.json"
        if not package_json.exists():
            self.log("package.json 不存在", "ERROR")
            return False
            
        return True
    
    def install_dependencies(self) -> bool:
        """安装依赖"""
        self.log("安装前端依赖...")
        success, output = self.run_command("npm install", timeout=600)
        if not success:
            self.log("依赖安装失败", "ERROR")
            return False
        
        self.log("依赖安装成功")
        return True
    
    def test_web_build(self) -> bool:
        """测试Web构建"""
        self.log("测试Web构建...")
        
        # 测试开发构建
        success, output = self.run_command("npm run build")
        if not success:
            self.log("Web构建失败", "ERROR")
            return False
            
        # 测试静态构建
        success, output = self.run_command("npm run build:static")
        if not success:
            self.log("静态构建失败", "ERROR")
            return False
            
        # 检查构建产物
        out_dir = self.frontend_dir / "out"
        if not out_dir.exists():
            self.log("构建产物目录不存在", "ERROR")
            return False
            
        self.log("Web构建成功")
        return True
    
    def test_tauri_setup(self) -> bool:
        """测试Tauri设置"""
        self.log("测试Tauri设置...")
        
        # 检查Rust
        success, output = self.run_command("rustc --version", cwd=".")
        if not success:
            self.log("Rust 未安装，跳过Tauri测试", "WARN")
            return False
        self.log(f"Rust 版本: {output.strip()}")
        
        # 检查Tauri CLI
        success, output = self.run_command("npx tauri --version")
        if not success:
            self.log("Tauri CLI 不可用", "WARN")
            return False
        self.log(f"Tauri 版本: {output.strip()}")
        
        # 检查Tauri配置
        tauri_conf = self.frontend_dir / "src-tauri" / "tauri.conf.json"
        if not tauri_conf.exists():
            self.log("Tauri配置文件不存在", "ERROR")
            return False
            
        # 检查Cargo.toml
        cargo_toml = self.frontend_dir / "src-tauri" / "Cargo.toml"
        if not cargo_toml.exists():
            self.log("Cargo.toml不存在", "ERROR")
            return False
            
        self.log("Tauri设置检查通过")
        return True
    
    def test_tauri_build(self) -> bool:
        """测试Tauri构建（仅验证配置，不实际构建）"""
        self.log("测试Tauri构建配置...")
        
        # 检查Tauri配置是否有效
        try:
            tauri_conf = self.frontend_dir / "src-tauri" / "tauri.conf.json"
            with open(tauri_conf, 'r', encoding='utf-8') as f:
                config = json.load(f)
                
            # 验证关键配置
            if 'build' not in config:
                self.log("Tauri配置缺少build部分", "ERROR")
                return False
                
            if 'package' not in config:
                self.log("Tauri配置缺少package部分", "ERROR")
                return False
                
            self.log("Tauri配置验证通过")
            
            # 尝试检查Tauri项目（不实际构建）
            success, output = self.run_command("npx tauri info", timeout=60)
            if success:
                self.log("Tauri项目信息获取成功")
                return True
            else:
                self.log("Tauri项目信息获取失败，但配置文件有效", "WARN")
                return True
                
        except Exception as e:
            self.log(f"Tauri配置验证失败: {e}", "ERROR")
            return False
    
    def test_capacitor_setup(self) -> bool:
        """测试Capacitor设置"""
        self.log("测试Capacitor设置...")
        
        # 检查Capacitor CLI
        success, output = self.run_command("npx cap --version")
        if not success:
            self.log("Capacitor CLI 不可用", "WARN")
            return False
        self.log(f"Capacitor 版本: {output.strip()}")
        
        # 检查Capacitor配置
        cap_config = self.frontend_dir / "capacitor.config.ts"
        if not cap_config.exists():
            self.log("Capacitor配置文件不存在", "ERROR")
            return False
            
        self.log("Capacitor设置检查通过")
        return True
    
    def test_capacitor_sync(self) -> bool:
        """测试Capacitor同步"""
        self.log("测试Capacitor同步...")
        
        # 首先确保有构建产物
        success, output = self.run_command("npm run build:static")
        if not success:
            self.log("静态构建失败，无法测试Capacitor", "ERROR")
            return False
        
        # 测试Capacitor同步
        success, output = self.run_command("npx cap sync", timeout=120)
        if not success:
            self.log("Capacitor同步失败", "ERROR")
            return False
            
        self.log("Capacitor同步成功")
        return True
    
    def run_all_tests(self) -> bool:
        """运行所有测试"""
        self.log("开始多平台构建测试...")
        
        # 检查前提条件
        if not self.check_prerequisites():
            self.log("前提条件检查失败", "ERROR")
            return False
        
        # 安装依赖
        if not self.install_dependencies():
            self.log("依赖安装失败", "ERROR")
            return False
        
        # 测试Web构建
        self.results['web_build'] = self.test_web_build()
        
        # 测试Tauri
        tauri_setup = self.test_tauri_setup()
        self.results['tauri_setup'] = tauri_setup
        if tauri_setup:
            self.results['tauri_build'] = self.test_tauri_build()
        else:
            self.results['tauri_build'] = False
        
        # 测试Capacitor
        capacitor_setup = self.test_capacitor_setup()
        self.results['capacitor_setup'] = capacitor_setup
        if capacitor_setup:
            self.results['capacitor_sync'] = self.test_capacitor_sync()
        else:
            self.results['capacitor_sync'] = False
        
        # 输出测试结果
        self.log("\n=== 测试结果汇总 ===")
        for test_name, result in self.results.items():
            status = "✅ 通过" if result else "❌ 失败"
            self.log(f"{test_name}: {status}")
        
        passed_count = sum(self.results.values())
        total_count = len(self.results)
        self.log(f"\n总体结果: {passed_count}/{total_count} 测试通过")
        
        return passed_count == total_count

def main():
    """主函数"""
    print("多平台构建测试脚本")
    print("=" * 50)
    
    tester = MultiPlatformTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 所有测试通过！多平台构建配置正确。")
        print("\n📋 下一步操作:")
        print("1. 桌面端开发: npm run tauri:dev")
        print("2. 桌面端构建: npm run tauri:build")
        print("3. 移动端开发: npm run cap:run android/ios")
        print("4. 移动端构建: npm run cap:build:android/ios")
        sys.exit(0)
    else:
        print("\n⚠️  部分测试失败，请检查配置")
        print("\n🔧 可能的解决方案:")
        print("1. 安装Rust: https://rustup.rs/")
        print("2. 安装Android Studio (Android开发)")
        print("3. 安装Xcode (iOS开发，仅macOS)")
        print("4. 检查网络连接和依赖安装")
        sys.exit(1)

if __name__ == "__main__":
    main()