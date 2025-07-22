'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Switch } from '@/components/ui/switch';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Separator } from '@/components/ui/separator';
import { Badge } from '@/components/ui/badge';
import {
  Settings,
  Bot,
  Globe,
  Zap,
  Save,
  RotateCcw,
  AlertCircle,
  CheckCircle
} from 'lucide-react';
import AppLayout from './layout/AppLayout';

interface CustomProvider {
  id: string;
  name: string;
  url: string;
  model: string;
  enabled: boolean;
  apiKey?: string;
}

interface LLMSettings {
  mode: 'auto' | 'manual';
  taskSpecific: boolean;
  defaultModel: string;
  defaultUrl: string;
  selectedProvider: 'openrouter' | 'moonlight' | 'moonshot' | 'custom' | 'none'; // 新增：当前选中的提供商
  taskModels: {
    [taskType: string]: {
      model: string;
      url: string;
    };
  };
  providers: {
    openrouter: {
      url: string;
      model: string;
      enabled: boolean;
      apiKey?: string;
    };
    moonlight: {
      url: string;
      model: string;
      enabled: boolean;
      apiKey?: string;
    };
    moonshot: {
      url: string;
      model: string;
      enabled: boolean;
      apiKey?: string;
    };
  };
  customProviders: CustomProvider[];
  selectedCustomProviderId?: string; // 新增：选中的自定义提供商ID
}

const DEFAULT_SETTINGS: LLMSettings = {
  mode: 'auto',
  taskSpecific: false,
  defaultModel: 'gpt-4',
  defaultUrl: 'https://api.openai.com/v1',
  selectedProvider: 'openrouter', // 默认选择OpenRouter
  taskModels: {
    'story_generation': {
      model: 'gpt-4',
      url: 'https://api.openai.com/v1'
    },
    'character_development': {
      model: 'claude-3-sonnet',
      url: 'https://api.anthropic.com/v1'
    },
    'world_building': {
      model: 'gpt-4',
      url: 'https://api.openai.com/v1'
    }
  },
  providers: {
    openrouter: {
      url: 'https://openrouter.ai/api/v1',
      model: 'anthropic/claude-3-sonnet',
      enabled: true,
      apiKey: ''
    },
    moonlight: {
      url: 'https://api.moonlight.ai/v1',
      model: 'moonlight/creative-writer',
      enabled: false,
      apiKey: ''
    },
    moonshot: {
      url: 'https://api.moonshot.cn/v1',
      model: 'moonshot-v1-auto',
      enabled: false,
      apiKey: ''
    }
  },
  customProviders: []
};

export default function SettingsPage() {
  const [settings, setSettings] = useState<LLMSettings>(DEFAULT_SETTINGS);
  const [isSaving, setIsSaving] = useState(false);
  const [saveStatus, setSaveStatus] = useState<'idle' | 'success' | 'error'>('idle');
  const [newProvider, setNewProvider] = useState<Partial<CustomProvider>>({
    name: '',
    url: '',
    model: '',
    enabled: true
  });

  // 加载设置
  useEffect(() => {
    const loadSettings = async () => {
      try {
        // 优先从后端加载设置
        console.log('🔄 Loading settings from backend...');
        const response = await fetch('http://localhost:8000/api/v1/settings/llm-settings');

        if (response.ok) {
          const backendSettings = await response.json();
          console.log('✅ Loaded settings from backend:', backendSettings);
          setSettings({ ...DEFAULT_SETTINGS, ...backendSettings });

          // 同步到localStorage作为备份
          localStorage.setItem('llm_settings', JSON.stringify(backendSettings));
          return;
        } else {
          console.warn('⚠️ Failed to load from backend, trying localStorage...');
        }
      } catch (error) {
        console.warn('⚠️ Backend not available, trying localStorage:', error);
      }

      // 如果后端加载失败，从localStorage加载
      try {
        const saved = localStorage.getItem('llm_settings');
        if (saved) {
          console.log('📱 Loaded settings from localStorage');
          setSettings({ ...DEFAULT_SETTINGS, ...JSON.parse(saved) });
        } else {
          console.log('🔧 Using default settings');
        }
      } catch (error) {
        console.error('❌ Failed to load settings:', error);
      }
    };

    loadSettings();
  }, []);

  // 保存设置
  const handleSave = async () => {
    setIsSaving(true);
    setSaveStatus('idle');

    try {
      // 保存到本地存储
      localStorage.setItem('llm_settings', JSON.stringify(settings));

      // 发送到后端API
      console.log('🚀 Sending settings to backend:', settings);
      const response = await fetch('http://localhost:8000/api/v1/settings/llm-settings', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(settings)
      });

      if (response.ok) {
        const result = await response.json();
        console.log('Settings saved to backend:', result);
        setSaveStatus('success');
      } else {
        throw new Error('Failed to save settings to backend');
      }

      setTimeout(() => setSaveStatus('idle'), 3000);
    } catch (error) {
      console.error('Failed to save settings:', error);
      setSaveStatus('error');
      setTimeout(() => setSaveStatus('idle'), 3000);
    } finally {
      setIsSaving(false);
    }
  };

  // 重置设置
  const handleReset = () => {
    setSettings(DEFAULT_SETTINGS);
    setSaveStatus('idle');
  };



  const updateSettings = (path: string, value: any) => {
    setSettings(prev => {
      const newSettings = { ...prev };
      const keys = path.split('.');
      let current: any = newSettings;

      for (let i = 0; i < keys.length - 1; i++) {
        if (!current[keys[i]]) current[keys[i]] = {};
        current = current[keys[i]];
      }

      current[keys[keys.length - 1]] = value;
      return newSettings;
    });
  };

  // 添加自定义提供商
  const addCustomProvider = () => {
    if (!newProvider.name || !newProvider.url || !newProvider.model) {
      alert('请填写完整的提供商信息');
      return;
    }

    const provider: CustomProvider = {
      id: `custom_${Date.now()}`,
      name: newProvider.name,
      url: newProvider.url,
      model: newProvider.model,
      enabled: newProvider.enabled || true,
      apiKey: newProvider.apiKey
    };

    setSettings(prev => ({
      ...prev,
      customProviders: [...prev.customProviders, provider]
    }));

    // 重置表单
    setNewProvider({
      name: '',
      url: '',
      model: '',
      enabled: true
    });
  };

  // 删除自定义提供商
  const removeCustomProvider = (id: string) => {
    setSettings(prev => ({
      ...prev,
      customProviders: prev.customProviders.filter(p => p.id !== id)
    }));
  };

  // 更新自定义提供商
  const updateCustomProvider = (id: string, updates: Partial<CustomProvider>) => {
    setSettings(prev => ({
      ...prev,
      customProviders: prev.customProviders.map(p =>
        p.id === id ? { ...p, ...updates } : p
      )
    }));
  };

  return (
    <AppLayout 
      navigationType="modern" 
      layoutType="page" 
      currentView="settings"
    >
      <div className="space-y-6">
        {/* 页面头部 */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
              <Settings className="w-8 h-8" />
              系统设置
            </h1>
            <p className="text-muted-foreground mt-1">
              配置AI模型、任务设置和系统偏好
            </p>
          </div>
          
          {/* 当前配置状态 */}
          <div className="flex items-center gap-4">
            {/* 当前模式 */}
            <div className="text-sm">
              <span className="text-muted-foreground">当前模式: </span>
              <Badge variant="outline">
                {settings.mode === 'auto' ? '自动选择' : '手动选择'}
              </Badge>
            </div>

            {/* 当前默认模型 */}
            <div className="text-sm">
              <span className="text-muted-foreground">默认模型: </span>
              <Badge variant="outline">
                {settings.defaultModel}
              </Badge>
            </div>

            {/* 保存状态 */}
            <div className="flex items-center gap-2">
              {saveStatus === 'success' && (
                <Badge variant="default" className="gap-2 bg-green-100 text-green-800">
                  <CheckCircle className="w-3 h-3" />
                  已保存
                </Badge>
              )}
              {saveStatus === 'error' && (
                <Badge variant="destructive" className="gap-2">
                  <AlertCircle className="w-3 h-3" />
                  保存失败
                </Badge>
              )}
            </div>
          </div>
        </div>

        <Tabs defaultValue="llm" className="w-full">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="llm">AI模型设置</TabsTrigger>
            <TabsTrigger value="providers">服务提供商</TabsTrigger>
            <TabsTrigger value="tasks">任务配置</TabsTrigger>
            <TabsTrigger value="general">通用设置</TabsTrigger>
          </TabsList>

          {/* AI模型设置 */}
          <TabsContent value="llm" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Bot className="w-5 h-5" />
                  模型选择模式
                </CardTitle>
                <CardDescription>
                  配置AI模型的选择方式和默认设置
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* 模式选择 */}
                <div className="space-y-3">
                  <Label>模型选择模式</Label>
                  <Select 
                    value={settings.mode} 
                    onValueChange={(value: 'auto' | 'manual') => updateSettings('mode', value)}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="auto">自动选择（根据任务类型）</SelectItem>
                      <SelectItem value="manual">手动选择（统一模型）</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                {/* 任务特定设置 */}
                <div className="flex items-center justify-between">
                  <div className="space-y-0.5">
                    <Label>任务特定模型</Label>
                    <p className="text-sm text-muted-foreground">
                      不同任务使用不同的AI模型
                    </p>
                  </div>
                  <Switch
                    checked={settings.taskSpecific}
                    onCheckedChange={(checked) => updateSettings('taskSpecific', checked)}
                  />
                </div>

                <Separator />

                {/* 默认模型设置 */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold">默认模型配置</h3>
                  
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label>默认模型</Label>
                      <Input
                        value={settings.defaultModel}
                        onChange={(e) => updateSettings('defaultModel', e.target.value)}
                        placeholder="gpt-4"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>API地址</Label>
                      <Input
                        value={settings.defaultUrl}
                        onChange={(e) => updateSettings('defaultUrl', e.target.value)}
                        placeholder="https://api.openai.com/v1"
                      />
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>


          </TabsContent>

          {/* 服务提供商配置 */}
          <TabsContent value="providers" className="space-y-6">
            {/* 内置提供商 */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Globe className="w-5 h-5" />
                  内置服务提供商
                </CardTitle>
                <CardDescription>
                  配置预设的AI服务提供商
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* 提供商选择 */}
                <div className="space-y-4">
                  <Label>选择服务提供商（单选）</Label>
                  <RadioGroup
                    value={settings.selectedProvider}
                    onValueChange={(value: 'openrouter' | 'moonlight' | 'moonshot' | 'custom' | 'none') => {
                      updateSettings('selectedProvider', value);
                      // 更新enabled状态
                      updateSettings('providers.openrouter.enabled', value === 'openrouter');
                      updateSettings('providers.moonlight.enabled', value === 'moonlight');
                      updateSettings('providers.moonshot.enabled', value === 'moonshot');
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
                        <div className="ml-6 space-y-4">
                          <div className="grid grid-cols-2 gap-4">
                            <div className="space-y-2">
                              <Label>模型</Label>
                              <Input
                                value={settings.providers.openrouter.model}
                                onChange={(e) => updateSettings('providers.openrouter.model', e.target.value)}
                                placeholder="anthropic/claude-3-sonnet"
                              />
                            </div>
                            <div className="space-y-2">
                              <Label>API地址</Label>
                              <Input
                                value={settings.providers.openrouter.url}
                                onChange={(e) => updateSettings('providers.openrouter.url', e.target.value)}
                                placeholder="https://openrouter.ai/api/v1"
                              />
                            </div>
                          </div>
                          <div className="space-y-2">
                            <Label>API密钥</Label>
                            <Input
                              type="password"
                              value={settings.providers.openrouter.apiKey || ''}
                              onChange={(e) => updateSettings('providers.openrouter.apiKey', e.target.value)}
                              placeholder="sk-or-v1-..."
                            />
                          </div>
                        </div>
                      )}
                    </div>

                    {/* Moonlight */}
                    <div className="space-y-4">
                      <div className="flex items-center space-x-2">
                        <RadioGroupItem value="moonlight" id="moonlight" />
                        <Label htmlFor="moonlight" className="text-lg font-semibold cursor-pointer">
                          Moonlight AI
                        </Label>
                        <Badge variant="outline">实验性</Badge>
                      </div>

                      {settings.selectedProvider === 'moonlight' && (
                        <div className="ml-6 space-y-4">
                          <div className="grid grid-cols-2 gap-4">
                            <div className="space-y-2">
                              <Label>模型</Label>
                              <Input
                                value={settings.providers.moonlight.model}
                                onChange={(e) => updateSettings('providers.moonlight.model', e.target.value)}
                                placeholder="moonlight/creative-writer"
                              />
                            </div>
                            <div className="space-y-2">
                              <Label>API地址</Label>
                              <Input
                                value={settings.providers.moonlight.url}
                                onChange={(e) => updateSettings('providers.moonlight.url', e.target.value)}
                                placeholder="https://api.moonlight.ai/v1"
                              />
                            </div>
                          </div>
                          <div className="space-y-2">
                            <Label>API密钥</Label>
                            <Input
                              type="password"
                              value={settings.providers.moonlight.apiKey || ''}
                              onChange={(e) => updateSettings('providers.moonlight.apiKey', e.target.value)}
                              placeholder="输入Moonlight API密钥"
                            />
                            <p className="text-sm text-muted-foreground">
                              请从Moonlight AI官网获取API密钥
                            </p>
                          </div>
                        </div>
                      )}
                    </div>

                    {/* Moonshot AI */}
                    <div className="space-y-4">
                      <div className="flex items-center space-x-2">
                        <RadioGroupItem value="moonshot" id="moonshot" />
                        <Label htmlFor="moonshot" className="font-medium">Moonshot AI</Label>
                        <Badge variant="secondary">国产</Badge>
                      </div>
                      {settings.selectedProvider === 'moonshot' && (
                        <div className="ml-6 space-y-4">
                          <div className="grid grid-cols-2 gap-4">
                            <div className="space-y-2">
                              <Label>模型</Label>
                              <Input
                                value={settings.providers.moonshot?.model || 'moonshot-v1-8k'}
                                onChange={(e) => updateSettings('providers.moonshot.model', e.target.value)}
                                placeholder="moonshot-v1-8k"
                              />
                            </div>
                            <div className="space-y-2">
                              <Label>API地址</Label>
                              <Input
                                value={settings.providers.moonshot?.url || 'https://api.moonshot.cn/v1'}
                                onChange={(e) => updateSettings('providers.moonshot.url', e.target.value)}
                                placeholder="https://api.moonshot.cn/v1"
                              />
                            </div>
                          </div>
                          <div className="space-y-2">
                            <Label>API密钥</Label>
                            <Input
                              type="password"
                              value={settings.providers.moonshot?.apiKey || ''}
                              onChange={(e) => updateSettings('providers.moonshot.apiKey', e.target.value)}
                              placeholder="sk-..."
                            />
                            <p className="text-sm text-muted-foreground">
                              请从Moonshot AI官网获取API密钥
                            </p>
                          </div>
                        </div>
                      )}
                    </div>

                    {/* 无提供商 */}
                    <div className="flex items-center space-x-2">
                      <RadioGroupItem value="none" id="none" />
                      <Label htmlFor="none" className="text-lg font-semibold cursor-pointer">
                        不使用内置提供商
                      </Label>
                      <Badge variant="destructive">仅自定义</Badge>
                    </div>
                  </RadioGroup>
                </div>
              </CardContent>
            </Card>

            {/* 自定义提供商 */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Bot className="w-5 h-5" />
                  自定义服务提供商
                </CardTitle>
                <CardDescription>
                  添加支持OpenAI SDK的自定义AI服务提供商
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* 添加新提供商表单 */}
                <div className="p-4 border rounded-lg bg-muted/50">
                  <h3 className="text-lg font-semibold mb-4">添加新提供商</h3>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label>提供商名称</Label>
                      <Input
                        value={newProvider.name || ''}
                        onChange={(e) => setNewProvider(prev => ({ ...prev, name: e.target.value }))}
                        placeholder="例如: DeepSeek"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>API地址</Label>
                      <Input
                        value={newProvider.url || ''}
                        onChange={(e) => setNewProvider(prev => ({ ...prev, url: e.target.value }))}
                        placeholder="https://api.deepseek.com/v1"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>默认模型</Label>
                      <Input
                        value={newProvider.model || ''}
                        onChange={(e) => setNewProvider(prev => ({ ...prev, model: e.target.value }))}
                        placeholder="deepseek-chat"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>API密钥 (可选)</Label>
                      <Input
                        type="password"
                        value={newProvider.apiKey || ''}
                        onChange={(e) => setNewProvider(prev => ({ ...prev, apiKey: e.target.value }))}
                        placeholder="sk-..."
                      />
                    </div>
                  </div>
                  <div className="mt-4">
                    <Button onClick={addCustomProvider} className="gap-2">
                      <Bot className="w-4 h-4" />
                      添加提供商
                    </Button>
                  </div>
                </div>

                {/* 自定义提供商列表 */}
                {settings.customProviders.length > 0 && (
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold">自定义提供商</h3>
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
                      className="space-y-4"
                    >
                      {settings.customProviders.map((provider) => (
                        <div key={provider.id} className="space-y-4">
                          <div className="flex items-center justify-between">
                            <div className="flex items-center space-x-2">
                              <RadioGroupItem value={provider.id} id={provider.id} />
                              <Label htmlFor={provider.id} className="font-semibold cursor-pointer">
                                {provider.name}
                              </Label>
                              <Badge variant="outline">自定义</Badge>
                            </div>
                            <Button
                              variant="destructive"
                              size="sm"
                              onClick={() => removeCustomProvider(provider.id)}
                            >
                              删除
                            </Button>
                          </div>

                          {settings.selectedProvider === 'custom' && settings.selectedCustomProviderId === provider.id && (
                            <div className="ml-6 grid grid-cols-2 gap-4">
                              <div className="space-y-2">
                                <Label>API地址</Label>
                                <Input
                                  value={provider.url}
                                  onChange={(e) => updateCustomProvider(provider.id, { url: e.target.value })}
                                />
                              </div>
                              <div className="space-y-2">
                                <Label>模型</Label>
                                <Input
                                  value={provider.model}
                                  onChange={(e) => updateCustomProvider(provider.id, { model: e.target.value })}
                                />
                              </div>
                              {provider.apiKey && (
                                <div className="space-y-2">
                                  <Label>API密钥</Label>
                                  <Input
                                    type="password"
                                    value={provider.apiKey}
                                    onChange={(e) => updateCustomProvider(provider.id, { apiKey: e.target.value })}
                                  />
                                </div>
                              )}
                            </div>
                          )}
                        </div>
                      ))}
                    </RadioGroup>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* 任务配置 */}
          <TabsContent value="tasks" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Zap className="w-5 h-5" />
                  任务特定模型
                </CardTitle>
                <CardDescription>
                  为不同类型的任务配置专用的AI模型
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {Object.entries(settings.taskModels).map(([taskType, config]) => (
                  <div key={taskType} className="space-y-4">
                    <h3 className="text-lg font-semibold capitalize">
                      {taskType.replace('_', ' ')}
                    </h3>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label>模型</Label>
                        <Input
                          value={config.model}
                          onChange={(e) => updateSettings(`taskModels.${taskType}.model`, e.target.value)}
                          placeholder="gpt-4"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>API地址</Label>
                        <Input
                          value={config.url}
                          onChange={(e) => updateSettings(`taskModels.${taskType}.url`, e.target.value)}
                          placeholder="https://api.openai.com/v1"
                        />
                      </div>
                    </div>
                    <Separator />
                  </div>
                ))}
              </CardContent>
            </Card>
          </TabsContent>

          {/* 通用设置 */}
          <TabsContent value="general" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>通用设置</CardTitle>
                <CardDescription>
                  系统通用配置和偏好设置
                </CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-muted-foreground">通用设置功能开发中...</p>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        {/* 操作按钮 */}
        <div className="flex justify-between">
          <Button
            variant="outline"
            onClick={handleReset}
            className="gap-2"
          >
            <RotateCcw className="w-4 h-4" />
            重置为默认
          </Button>
          
          <Button
            onClick={handleSave}
            disabled={isSaving}
            className="gap-2"
          >
            {isSaving ? (
              <>
                <div className="w-4 h-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                保存中...
              </>
            ) : (
              <>
                <Save className="w-4 h-4" />
                保存设置
              </>
            )}
          </Button>
        </div>
      </div>
    </AppLayout>
  );
}
