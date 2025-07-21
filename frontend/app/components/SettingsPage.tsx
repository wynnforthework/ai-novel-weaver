'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Switch } from '@/components/ui/switch';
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
  ArrowLeft,
  AlertCircle,
  CheckCircle
} from 'lucide-react';
import AppLayout from './layout/AppLayout';

interface LLMSettings {
  mode: 'auto' | 'manual';
  taskSpecific: boolean;
  defaultModel: string;
  defaultUrl: string;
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
    };
    moonlight: {
      url: string;
      model: string;
      enabled: boolean;
    };
  };
}

const DEFAULT_SETTINGS: LLMSettings = {
  mode: 'auto',
  taskSpecific: false,
  defaultModel: 'gpt-4',
  defaultUrl: 'https://api.openai.com/v1',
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
      enabled: true
    },
    moonlight: {
      url: 'https://api.moonlight.ai/v1',
      model: 'moonlight/creative-writer',
      enabled: false
    }
  }
};

export default function SettingsPage() {
  const [settings, setSettings] = useState<LLMSettings>(DEFAULT_SETTINGS);
  const [isSaving, setIsSaving] = useState(false);
  const [saveStatus, setSaveStatus] = useState<'idle' | 'success' | 'error'>('idle');

  // 加载设置
  useEffect(() => {
    const loadSettings = () => {
      try {
        const saved = localStorage.getItem('llm_settings');
        if (saved) {
          setSettings({ ...DEFAULT_SETTINGS, ...JSON.parse(saved) });
        }
      } catch (error) {
        console.error('Failed to load settings:', error);
      }
    };
    loadSettings();
  }, []);

  // 保存设置
  const handleSave = async () => {
    setIsSaving(true);
    setSaveStatus('idle');
    
    try {
      localStorage.setItem('llm_settings', JSON.stringify(settings));
      
      // 模拟API调用
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      setSaveStatus('success');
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

  // 返回主页
  const handleBack = () => {
    window.location.href = '/';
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

  return (
    <AppLayout 
      navigationType="modern" 
      layoutType="page" 
      currentView="settings"
    >
      <div className="space-y-6">
        {/* 页面头部 */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Button
              variant="outline"
              size="sm"
              onClick={handleBack}
              className="gap-2"
            >
              <ArrowLeft className="w-4 h-4" />
              返回
            </Button>
            <div>
              <h1 className="text-3xl font-bold text-foreground flex items-center gap-3">
                <Settings className="w-8 h-8" />
                系统设置
              </h1>
              <p className="text-muted-foreground mt-1">
                配置AI模型、任务设置和系统偏好
              </p>
            </div>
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

        <Tabs defaultValue="llm" className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="llm">AI模型设置</TabsTrigger>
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

            {/* 服务提供商设置 */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Globe className="w-5 h-5" />
                  服务提供商
                </CardTitle>
                <CardDescription>
                  配置不同的AI服务提供商
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* OpenRouter */}
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="text-lg font-semibold">OpenRouter</h3>
                    <Switch
                      checked={settings.providers.openrouter.enabled}
                      onCheckedChange={(checked) => updateSettings('providers.openrouter.enabled', checked)}
                    />
                  </div>
                  
                  {settings.providers.openrouter.enabled && (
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
                  )}
                </div>

                <Separator />

                {/* Moonlight */}
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="text-lg font-semibold">Moonlight</h3>
                    <Switch
                      checked={settings.providers.moonlight.enabled}
                      onCheckedChange={(checked) => updateSettings('providers.moonlight.enabled', checked)}
                    />
                  </div>
                  
                  {settings.providers.moonlight.enabled && (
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
                  )}
                </div>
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
