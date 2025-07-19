# AI小说编织者 - 多平台构建指南

本指南将帮助你构建支持桌面端（Tauri）和移动端（Capacitor）的AI小说编织者应用程序。

## 🚀 快速开始

### 环境要求

**通用要求：**
- Node.js 18+
- npm 或 pnpm

**桌面端（Tauri）要求：**
- Rust 1.70+
- 系统特定依赖（见下文）

**移动端（Capacitor）要求：**
- Android Studio（Android开发）
- Xcode（iOS开发，仅macOS）

## 📦 安装依赖

```bash
cd frontend
npm install
```

## 🖥️ 桌面端构建（Tauri）

### 1. 安装Rust

**Windows:**
```bash
winget install Rustlang.Rust.GNU
# 或者从 https://rustup.rs/ 下载安装
```

**macOS:**
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

**Linux (Ubuntu/Debian):**
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
sudo apt update
sudo apt install libwebkit2gtk-4.0-dev build-essential curl wget libssl-dev libgtk-3-dev libayatana-appindicator3-dev librsvg2-dev
```

### 2. 开发模式

```bash
# 启动开发服务器
npm run tauri:dev
```

### 3. 构建桌面应用

```bash
# 构建所有平台
npm run tauri:build:all

# 或者构建特定平台
npm run tauri:build -- --target x86_64-pc-windows-msvc  # Windows
npm run tauri:build -- --target x86_64-apple-darwin     # macOS Intel
npm run tauri:build -- --target aarch64-apple-darwin    # macOS Apple Silicon
npm run tauri:build -- --target x86_64-unknown-linux-gnu # Linux
```

构建产物位置：`src-tauri/target/release/bundle/`

## 📱 移动端构建（Capacitor）

### 1. 初始化Capacitor（首次运行）

```bash
# 添加平台
npm run cap:add ios
npm run cap:add android
```

### 2. Android开发

**安装Android Studio:**
- 下载并安装 [Android Studio](https://developer.android.com/studio)
- 安装Android SDK和构建工具
- 配置环境变量

**构建Android应用:**
```bash
# 构建并同步
npm run cap:build:android

# 或者分步执行
npm run cap:build
npm run cap:open android  # 在Android Studio中打开
```

### 3. iOS开发（仅macOS）

**要求:**
- macOS 10.15+
- Xcode 12+
- iOS开发者账号（发布到App Store需要）

**构建iOS应用:**
```bash
# 构建并同步
npm run cap:build:ios

# 或者分步执行
npm run cap:build
npm run cap:open ios  # 在Xcode中打开
```

## 🔧 配置说明

### API端点配置

应用会根据运行环境自动选择API端点：

- **开发环境**: `http://localhost:8000`
- **桌面端生产**: 可配置本地或远程API
- **移动端生产**: 通常使用远程API

通过环境变量 `NEXT_PUBLIC_API_URL` 配置：

```bash
# .env.local
NEXT_PUBLIC_API_URL=https://your-api-domain.com
```

### 平台特定功能

**桌面端（Tauri）功能:**
- 文件系统访问
- 系统托盘
- 原生菜单
- 自动更新
- 系统通知

**移动端（Capacitor）功能:**
- 触觉反馈
- 状态栏管理
- 键盘适配
- 文件分享
- 应用状态管理

## 📋 构建脚本说明

```json
{
  "scripts": {
    // 开发
    "dev": "next dev",
    "build": "next build",
    "build:static": "BUILD_MODE=static next build",
    
    // Tauri桌面端
    "tauri:dev": "tauri dev",
    "tauri:build": "tauri build",
    "tauri:build:all": "npm run build:static && tauri build",
    
    // Capacitor移动端
    "cap:build": "npm run build:static && cap sync",
    "cap:build:android": "npm run cap:build && cap build android",
    "cap:build:ios": "npm run cap:build && cap build ios",
    "cap:open": "cap open",
    "cap:run": "cap run"
  }
}
```

## 🎯 发布流程

### 桌面端发布

1. **Windows:**
   - 生成 `.msi` 安装包
   - 可选：代码签名证书

2. **macOS:**
   - 生成 `.dmg` 或 `.app` 包
   - 需要：Apple开发者账号和证书

3. **Linux:**
   - 生成 `.deb`、`.rpm` 或 `.AppImage`

### 移动端发布

1. **Android:**
   - 生成签名的 `.apk` 或 `.aab`
   - 发布到Google Play Store

2. **iOS:**
   - 通过Xcode构建和签名
   - 发布到App Store

## 🔍 调试和测试

### 桌面端调试
```bash
# 开发模式（带调试工具）
npm run tauri:dev

# 查看Rust日志
RUST_LOG=debug npm run tauri:dev
```

### 移动端调试
```bash
# Android调试
npm run cap:run android

# iOS调试
npm run cap:run ios

# 查看设备日志
npx cap run android --livereload
npx cap run ios --livereload
```

## 📁 项目结构

```
frontend/
├── app/                          # Next.js应用
│   ├── components/
│   │   └── platform/            # 平台特定组件
│   ├── hooks/                   # 平台检测Hook
│   └── lib/                     # 工具库
├── src-tauri/                   # Tauri桌面端配置
│   ├── src/main.rs             # Rust主程序
│   ├── Cargo.toml              # Rust依赖
│   └── tauri.conf.json         # Tauri配置
├── capacitor.config.ts          # Capacitor移动端配置
├── next.config.mjs             # Next.js配置
└── package.json                # 项目依赖和脚本
```

## 🚨 常见问题

### 1. Tauri构建失败
- 确保Rust版本 >= 1.70
- 检查系统依赖是否安装完整
- 查看构建日志中的具体错误

### 2. Capacitor同步失败
- 确保先运行 `npm run build:static`
- 检查 `capacitor.config.ts` 配置
- 清理并重新同步：`npx cap clean && npm run cap:build`

### 3. 移动端API连接问题
- 检查网络权限配置
- 确保API端点可从移动设备访问
- 考虑CORS配置

### 4. 文件系统权限问题
- 桌面端：检查Tauri权限配置
- 移动端：确保请求了必要的存储权限

## 🔄 自动化构建

可以使用GitHub Actions等CI/CD工具自动化构建流程：

```yaml
# .github/workflows/build.yml
name: Build Multi-Platform
on: [push, pull_request]

jobs:
  build-desktop:
    strategy:
      matrix:
        platform: [ubuntu-latest, windows-latest, macos-latest]
    runs-on: ${{ matrix.platform }}
    steps:
      - uses: actions/checkout@v3
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: 18
      - name: Install Rust
        uses: dtolnay/rust-toolchain@stable
      - name: Install dependencies
        run: npm install
        working-directory: frontend
      - name: Build Tauri app
        run: npm run tauri:build:all
        working-directory: frontend
```

## 📞 支持

如果遇到问题，请：
1. 查看相关平台的官方文档
2. 检查GitHub Issues
3. 提交新的Issue并附上详细的错误信息

---

**祝你构建愉快！🎉**