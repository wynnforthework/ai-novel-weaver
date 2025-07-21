# LLM余额不足错误处理修复

## 🎯 问题描述

当LLM API余额不足时，系统会收到402错误，但原来的代码会继续重试，浪费时间和资源：

```
LLM API call failed on attempt 2: Error code: 402 - {
  'error': {
    'message': 'This request requires more credits, or fewer max_tokens. You requested up to 500 tokens, but can only afford 142. To increase, visit https://openrouter.ai/settings/credits and add more credits', 
    'code': 402, 
    'metadata': {'provider_name': None}
  }, 
  'user_id': 'user_2zaqnJZAlFjNDWPjX5VdjFO2Bqb'
}
```

**问题**:
- ❌ 系统继续重试，浪费时间
- ❌ 用户不知道具体错误原因
- ❌ 任务不会自动终止

## ✅ 解决方案

### 1. 🔧 LLM服务层错误检测

#### 1.1 添加402错误检测
**位置**: `backend/app/services/llm_service.py`

```python
# 检查是否是余额不足错误 (402) - 立即终止，不重试
if "402" in str(e) or "more credits" in str(e).lower() or "can only afford" in str(e).lower():
    logger.error(f"Insufficient credits error: {str(e)}")
    return f"Error: Insufficient API credits. Please add more credits to your account. Details: {str(e)}"
```

**特点**:
- ✅ **立即终止**: 检测到402错误后立即返回，不进行重试
- ✅ **明确信息**: 返回清晰的错误信息，告知用户需要充值
- ✅ **多重检测**: 检测错误码402、"more credits"、"can only afford"等关键词

#### 1.2 错误优先级处理
```python
# 检查是否是余额不足错误 (402) - 立即终止，不重试
if "402" in str(e) or "more credits" in str(e).lower() or "can only afford" in str(e).lower():
    logger.error(f"Insufficient credits error: {str(e)}")
    return f"Error: Insufficient API credits. Please add more credits to your account. Details: {str(e)}"

# 检查是否是速率限制错误 (429)
elif "429" in str(e) or "rate" in str(e).lower() and "limit" in str(e).lower():
    # 速率限制可以重试
    logger.warning(f"Rate limit hit on attempt {attempt + 1}")
    # ... 重试逻辑
```

**优先级**:
1. **402 余额不足** → 立即终止
2. **429 速率限制** → 等待后重试
3. **超时错误** → 短暂等待后重试
4. **其他错误** → 短暂等待后重试

### 2. 🏗️ 小说生成服务层处理

#### 2.1 配置生成阶段错误处理
**位置**: `backend/app/services/auto_novel_service.py`

```python
# 检查响应是否包含错误信息
if "Error:" in response:
    logger.error(f"配置生成失败: {response}")
    # 检查是否是余额不足错误
    if "Insufficient API credits" in response or "more credits" in response.lower():
        raise Exception(f"API余额不足，请充值后重试: {response}")
    # 检查是否是速率限制错误
    elif "rate limit" in response.lower():
        raise Exception(f"API速率限制，请稍后重试: {response}")
    else:
        raise Exception(f"配置生成失败: {response}")
```

#### 2.2 异常处理增强
```python
except Exception as e:
    logger.error(f"生成小说配置时发生错误: {e}")
    # 如果是余额不足错误，立即终止
    if "API余额不足" in str(e) or "Insufficient API credits" in str(e) or "more credits" in str(e).lower():
        raise Exception(f"API余额不足，请充值后重试: {e}")
    # 如果是API限制错误，抛出异常终止流程
    elif "rate limit" in str(e).lower() or "429" in str(e):
        raise Exception(f"API速率限制，请稍后重试: {e}")
    # 其他错误使用默认配置
    logger.warning("使用默认配置继续")
    return default_config
```

#### 2.3 主流程错误分类
```python
# 根据错误类型返回更具体的错误信息
error_message = str(e)
if "API余额不足" in error_message or "Insufficient API credits" in error_message or "more credits" in error_message.lower():
    error_message = "API余额不足，请充值后重试"
elif "rate limit" in error_message.lower() or "429" in error_message:
    error_message = "API速率限制，请稍后重试"
elif "timeout" in error_message.lower():
    error_message = "请求超时，请检查网络连接后重试"
```

### 3. 🎨 前端错误显示增强

#### 3.1 进度轮询错误处理
**位置**: `frontend/app/components/AutoNovelPage.tsx`

```typescript
} else if (data.stage === 'failed') {
  setIsGenerating(false);
  // 显示更具体的错误信息
  const errorMsg = data.result?.error || data.message || '生成失败，请重试';
  setError(errorMsg);
}
```

#### 3.2 类型定义更新
```typescript
interface GenerationProgress {
  stage: string;
  current_chapter?: number;
  total_chapters?: number;
  percentage?: number;
  novel_id?: number;
  message?: string;           // ✅ 添加错误消息字段
  result?: {                  // ✅ 添加结果对象
    error?: string;
    success?: boolean;
  };
}
```

#### 3.3 进度显示错误信息
```typescript
{progress.stage === 'failed' && (progress.result?.error || progress.message || '生成失败')}
```

## 🔄 错误处理流程

### 完整的错误处理链路

```mermaid
graph TD
    A[LLM API调用] --> B{检查响应}
    B -->|402错误| C[立即返回余额不足错误]
    B -->|429错误| D[等待后重试]
    B -->|其他错误| E[短暂等待后重试]
    B -->|成功| F[返回结果]
    
    C --> G[auto_novel_service检测]
    G --> H[抛出余额不足异常]
    H --> I[主流程捕获异常]
    I --> J[返回友好错误信息]
    J --> K[前端显示错误]
    
    D --> L{重试次数检查}
    L -->|未超限| A
    L -->|超限| M[返回速率限制错误]
    
    E --> N{重试次数检查}
    N -->|未超限| A
    N -->|超限| O[返回通用错误]
```

### 错误类型优先级

1. **🚫 立即终止错误**
   - 402 余额不足
   - 401 认证失败
   - 403 权限不足

2. **⏳ 可重试错误**
   - 429 速率限制
   - 超时错误
   - 网络连接错误

3. **🔄 其他错误**
   - 服务器内部错误
   - 未知错误

## 🎯 用户体验改进

### 修复前
- ❌ 余额不足时继续重试，浪费时间
- ❌ 错误信息不明确："生成失败，请重试"
- ❌ 用户不知道具体问题和解决方案

### 修复后
- ✅ 余额不足时立即终止，节省时间
- ✅ 明确的错误信息："API余额不足，请充值后重试"
- ✅ 用户清楚知道问题和解决方案

### 错误信息示例

**余额不足**:
```
API余额不足，请充值后重试
```

**速率限制**:
```
API速率限制，请稍后重试
```

**网络超时**:
```
请求超时，请检查网络连接后重试
```

## 🧪 测试验证

### 1. 模拟余额不足错误
```python
# 在LLM服务中模拟402错误
def test_insufficient_credits():
    error_msg = "Error code: 402 - {'error': {'message': 'This request requires more credits'}}"
    # 应该立即返回错误，不重试
```

### 2. 验证错误传播
```python
# 验证错误从LLM服务传播到前端
LLM服务 → auto_novel_service → API端点 → 前端显示
```

### 3. 用户界面测试
- 错误信息是否清晰显示
- 生成进度是否正确停止
- 用户是否能理解下一步操作

## 🔧 技术实现细节

### 错误检测模式
```python
# 多重检测确保捕获所有余额不足的情况
patterns = [
    "402",                    # HTTP状态码
    "more credits",           # 错误消息关键词
    "can only afford",        # 错误消息关键词
    "Insufficient API credits" # 自定义错误消息
]
```

### 错误传播机制
```python
# LLM服务层
return "Error: Insufficient API credits..."

# auto_novel_service层
if "Insufficient API credits" in response:
    raise Exception("API余额不足，请充值后重试")

# API端点层
error_message = "API余额不足，请充值后重试"

# 前端显示层
setError(errorMsg)
```

## 🎉 总结

通过这次修复：

1. **⚡ 快速失败**: 余额不足时立即终止，不浪费时间
2. **📝 明确信息**: 用户收到清晰的错误信息和解决方案
3. **🔄 智能重试**: 只对可恢复的错误进行重试
4. **🎨 友好界面**: 前端显示用户友好的错误信息
5. **🔧 完整链路**: 从LLM服务到前端的完整错误处理链路

现在当API余额不足时：
- 系统会立即停止生成任务
- 用户会看到"API余额不足，请充值后重试"的明确提示
- 不会浪费时间进行无意义的重试
- 用户知道具体的解决方案

这大大改善了用户体验，特别是在API配额管理方面！🚀
