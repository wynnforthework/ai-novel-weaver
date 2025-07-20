# 连接问题修复指南

## 🔍 问题诊断

错误信息：`Failed to proxy http://192.168.31.112:8000/api/v1/novels/19/pipeline/execution-data Error: socket hang up`

这个错误表明前端无法连接到后端API。

## 🛠️ 解决方案

### 1. 修复前端代理配置

**问题**：前端配置中的IP地址不正确
**解决**：修改 `frontend/next.config.mjs`

```javascript
// 修复前
destination: 'http://192.168.31.112:8000/api/:path*',

// 修复后
destination: 'http://localhost:8000/api/:path*',
```

### 2. 启动后端服务

在终端中执行以下命令：

```bash
# 进入后端目录
cd backend

# 启动后端服务
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 重启前端服务

在另一个终端中执行：

```bash
# 进入前端目录
cd frontend

# 重启前端服务
npm run dev
```

### 4. 验证连接

使用浏览器或curl测试：

```bash
# 测试后端健康状态
curl http://localhost:8000/health

# 测试API端点
curl http://localhost:8000/api/v1/novels/1/pipeline/execution-data
```

## 🔧 常见问题排查

### 问题1：端口被占用
```bash
# 检查端口占用
netstat -an | findstr :8000

# 如果被占用，杀死进程
taskkill /F /PID <进程ID>
```

### 问题2：防火墙阻止
- 检查Windows防火墙设置
- 允许Python和Node.js通过防火墙

### 问题3：依赖缺失
```bash
# 安装后端依赖
cd backend
pip install -r requirements.txt

# 安装前端依赖
cd frontend
npm install
```

### 问题4：数据库连接问题
```bash
# 检查数据库配置
cd backend
python -c "from app.db.session import engine; print('Database connection OK')"
```

## 📋 完整启动流程

1. **启动后端**：
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **启动前端**：
   ```bash
   cd frontend
   npm run dev
   ```

3. **验证服务**：
   - 后端：http://localhost:8000/health
   - 前端：http://localhost:3000

4. **测试流水线监控**：
   - 进入创作台
   - 点击"流水线监控"阶段
   - 或在一键写小说中点击"显示流水线监控"

## 🎯 预期结果

修复后，您应该能够：
- ✅ 正常访问前端应用
- ✅ 查看流水线监控数据
- ✅ 在一键写小说中看到实时执行情况
- ✅ 不再出现 "socket hang up" 错误

## 📞 如果问题仍然存在

1. 检查控制台错误信息
2. 查看后端日志输出
3. 确认网络连接正常
4. 重启所有服务

---

**注意**：确保后端和前端都在运行，并且端口配置正确。 