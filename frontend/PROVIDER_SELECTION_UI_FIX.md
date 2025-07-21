# 服务提供商选择UI逻辑修复

## 🎯 问题描述

用户发现服务提供商不是单选的，询问是支持多选还是UI逻辑错误。

### 🔍 问题分析

经过检查发现这确实是一个**UI逻辑错误**：

#### 原始设计问题
1. **前端UI**: 使用Switch组件，暗示用户可以同时启用多个服务提供商
2. **后端逻辑**: 在`_get_current_provider_config`方法中，只选择第一个启用的提供商
3. **用户困惑**: 用户可能启用了多个提供商，但不知道实际使用的是哪一个

#### 代码证据

**前端UI（原始）**:
```typescript
<Switch
  checked={settings.providers.openrouter.enabled}
  onCheckedChange={(checked) => updateSettings('providers.openrouter.enabled', checked)}
/>
```

**后端逻辑（原始）**:
```python
# 自动模式：优先使用启用的内置提供商
for provider_name, config in self.settings.providers.items():
    if config.get('enabled', False):
        return "", config.get('url', ''), config.get('model', '')  # 只返回第一个找到的
```

**问题**:
- UI暗示多选，但后端只用第一个
- 用户不知道实际使用的是哪个提供商
- 配置不明确，容易产生误解

## ✅ 解决方案

将UI改为**单选模式**，与后端逻辑保持一致。

### 1. 🎨 前端UI修复

#### 1.1 更新类型定义
**位置**: `frontend/app/components/SettingsPage.tsx`

```typescript
interface LLMSettings {
  mode: 'auto' | 'manual';
  taskSpecific: boolean;
  defaultModel: string;
  defaultUrl: string;
  selectedProvider: 'openrouter' | 'moonlight' | 'custom' | 'none'; // ✅ 新增
  selectedCustomProviderId?: string; // ✅ 新增：选中的自定义提供商ID
  taskModels: { ... };
  providers: { ... };
  customProviders: CustomProvider[];
}
```

#### 1.2 使用RadioGroup替代Switch
```typescript
<RadioGroup
  value={settings.selectedProvider}
  onValueChange={(value: 'openrouter' | 'moonlight' | 'custom' | 'none') => {
    updateSettings('selectedProvider', value);
    // 更新enabled状态
    updateSettings('providers.openrouter.enabled', value === 'openrouter');
    updateSettings('providers.moonlight.enabled', value === 'moonlight');
  }}
  className="space-y-4"
>
  {/* OpenRouter */}
  <div className="space-y-4">
    <div className="flex items-center space-x-2">
      <RadioGroupItem value="openrouter" id="openrouter" />
      <Label htmlFor="openrouter" className="text-lg font-semibold cursor-pointer">
        OpenRouter
      </Label>
      <Badge variant="secondary">推荐</Badge>
    </div>
    
    {settings.selectedProvider === 'openrouter' && (
      <div className="ml-6 grid grid-cols-2 gap-4">
        {/* 配置字段 */}
      </div>
    )}
  </div>
  
  {/* 其他提供商... */}
</RadioGroup>
```

#### 1.3 自定义提供商单选
```typescript
<RadioGroup
  value={settings.selectedProvider === 'custom' ? settings.selectedCustomProviderId : ''}
  onValueChange={(value) => {
    if (value) {
      updateSettings('selectedProvider', 'custom');
      updateSettings('selectedCustomProviderId', value);
      // 禁用内置提供商
      updateSettings('providers.openrouter.enabled', false);
      updateSettings('providers.moonlight.enabled', false);
      // 更新自定义提供商状态
      settings.customProviders.forEach(provider => {
        updateCustomProvider(provider.id, { enabled: provider.id === value });
      });
    }
  }}
>
  {settings.customProviders.map((provider) => (
    <div key={provider.id}>
      <div className="flex items-center space-x-2">
        <RadioGroupItem value={provider.id} id={provider.id} />
        <Label htmlFor={provider.id} className="font-semibold cursor-pointer">
          {provider.name}
        </Label>
        <Badge variant="outline">自定义</Badge>
      </div>
      {/* 配置字段 */}
    </div>
  ))}
</RadioGroup>
```

### 2. 🔧 后端逻辑优化

#### 2.1 更新LLMSettings类
**位置**: `backend/app/services/llm_service.py`

```python
class LLMSettings:
    def __init__(self, settings_dict: Optional[Dict] = None):
        # ... 其他字段
        
        # ✅ 新增：当前选中的提供商
        self.selected_provider = settings_dict.get('selectedProvider', 'openrouter')
        self.selected_custom_provider_id = settings_dict.get('selectedCustomProviderId', None)
```

#### 2.2 优化提供商配置获取
```python
def _get_current_provider_config(self) -> tuple[str, str, str]:
    """根据设置获取当前提供商的配置"""
    # 如果是手动模式，使用默认配置
    if self.settings.mode == 'manual':
        return "", self.settings.default_url, self.settings.default_model

    # ✅ 自动模式：根据选中的提供商获取配置
    if self.settings.selected_provider == 'openrouter':
        config = self.settings.providers.get('openrouter', {})
        return "", config.get('url', ''), config.get('model', '')
    elif self.settings.selected_provider == 'moonlight':
        config = self.settings.providers.get('moonlight', {})
        return "", config.get('url', ''), config.get('model', '')
    elif self.settings.selected_provider == 'custom' and self.settings.selected_custom_provider_id:
        # 查找选中的自定义提供商
        for provider in self.settings.custom_providers:
            if provider.get('id') == self.settings.selected_custom_provider_id:
                return provider.get('apiKey', ''), provider.get('url', ''), provider.get('model', '')

    # 默认配置
    return "", self.settings.default_url, self.settings.default_model
```

#### 2.3 更新API模型
**位置**: `backend/app/api/v1/llm_settings.py`

```python
class LLMSettingsRequest(BaseModel):
    mode: str
    taskSpecific: bool
    defaultModel: str
    defaultUrl: str
    selectedProvider: str  # ✅ 新增
    selectedCustomProviderId: Optional[str] = None  # ✅ 新增
    taskModels: Dict[str, Dict[str, str]]
    providers: Dict[str, Dict[str, Any]]
    customProviders: List[CustomProvider]
```

## 🎯 修复效果

### 修复前
- ❌ **UI混乱**: Switch组件暗示多选，但实际单选
- ❌ **逻辑不明**: 用户不知道实际使用哪个提供商
- ❌ **配置冲突**: 多个提供商同时启用时，只用第一个

### 修复后
- ✅ **UI清晰**: RadioGroup明确表示单选
- ✅ **逻辑一致**: 前后端逻辑完全匹配
- ✅ **配置明确**: 用户清楚知道当前使用的提供商
- ✅ **用户友好**: 添加了推荐标签和状态指示

## 🎨 UI改进细节

### 1. 提供商状态标签
```typescript
<Badge variant="secondary">推荐</Badge>      // OpenRouter
<Badge variant="outline">实验性</Badge>      // Moonlight
<Badge variant="destructive">仅自定义</Badge> // 无内置提供商
<Badge variant="outline">自定义</Badge>      // 自定义提供商
```

### 2. 选项组织
- **内置提供商**: OpenRouter（推荐）、Moonlight（实验性）
- **特殊选项**: "不使用内置提供商"（仅使用自定义）
- **自定义提供商**: 动态列表，支持添加/删除

### 3. 配置显示
- 只有选中的提供商才显示配置字段
- 使用缩进（ml-6）表示层级关系
- 配置字段包括：模型、API地址、API密钥（可选）

## 🔄 用户体验流程

### 选择内置提供商
1. 用户点击RadioButton选择提供商
2. 系统自动禁用其他提供商
3. 显示选中提供商的配置字段
4. 用户可以修改模型和API地址

### 选择自定义提供商
1. 用户添加自定义提供商
2. 在自定义提供商列表中选择
3. 系统自动禁用内置提供商
4. 显示选中自定义提供商的配置字段

### 配置保存
1. 前端发送完整的配置到后端
2. 后端根据selectedProvider字段确定使用的提供商
3. LLM服务使用明确的提供商配置

## 🧪 测试验证

### 1. UI测试
- ✅ 只能选择一个提供商
- ✅ 选择后正确显示配置字段
- ✅ 标签和状态正确显示

### 2. 逻辑测试
- ✅ 前端选择与后端使用一致
- ✅ 配置保存和加载正确
- ✅ API调用使用正确的提供商

### 3. 用户体验测试
- ✅ 用户清楚知道当前使用的提供商
- ✅ 配置过程直观明了
- ✅ 错误状态处理得当

## 🎉 总结

这次修复解决了一个重要的UI/UX问题：

1. **🔧 技术层面**: 前后端逻辑现在完全一致
2. **🎨 UI层面**: 从混乱的多选改为清晰的单选
3. **👥 用户层面**: 用户现在清楚知道系统的行为
4. **🛡️ 可靠性**: 避免了配置冲突和意外行为

**答案**: 这是一个UI逻辑错误，现在已经修复为正确的单选模式。用户现在可以清楚地选择一个服务提供商，系统行为也更加可预测和可靠。🚀
