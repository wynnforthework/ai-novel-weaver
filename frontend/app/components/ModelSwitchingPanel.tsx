import React, { useState, useEffect } from 'react';

// 类型定义
interface ModelConfig {
  model_id: string;
  provider: string;
  name: string;
  description: string;
  strengths: string[];
  max_tokens: number;
  temperature: number;
  cost_per_1k_tokens: number;
}

interface TaskModelConfig {
  task_type: string;
  model_id: string;
  model_name: string;
}

interface TaskType {
  value: string;
  name: string;
  description: string;
}

interface ModelPreset {
  id: string;
  name: string;
  description: string;
  icon: string;
  config: { [key: string]: string };
  strengths: string[];
}

interface ModelSwitchingPanelProps {
  isOpen: boolean;
  onClose: () => void;
}

// 图标组件
const CpuChipIcon = () => (
  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
  </svg>
);

const SparklesIcon = () => (
  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
  </svg>
);

const CheckIcon = () => (
  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
  </svg>
);

const XIcon = () => (
  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
  </svg>
);

const CogIcon = () => (
  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
  </svg>
);

const PlayIcon = () => (
  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.828 14.828a4 4 0 01-5.656 0M9 10h1.586a1 1 0 01.707.293l2.414 2.414a1 1 0 00.707.293H15M9 10V9a2 2 0 012-2h2a2 2 0 012 2v1m-6 0V10a2 2 0 002 2h2a2 2 0 002-2V9" />
  </svg>
);

export default function ModelSwitchingPanel({ isOpen, onClose }: ModelSwitchingPanelProps) {
  const [availableModels, setAvailableModels] = useState<ModelConfig[]>([]);
  const [currentConfig, setCurrentConfig] = useState<TaskModelConfig[]>([]);
  const [taskTypes, setTaskTypes] = useState<TaskType[]>([]);
  const [modelPresets, setModelPresets] = useState<ModelPreset[]>([]);
  const [selectedTask, setSelectedTask] = useState<string>('');
  const [selectedModel, setSelectedModel] = useState<string>('');
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [testResult, setTestResult] = useState<string>('');
  const [isTestingModel, setIsTestingModel] = useState(false);
  const [isApplyingPreset, setIsApplyingPreset] = useState(false);
  const [activeTab, setActiveTab] = useState<'config' | 'presets' | 'models' | 'test'>('config');

  // 获取可用模型
  const fetchAvailableModels = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/llm/models');
      if (response.ok) {
        const data = await response.json();
        setAvailableModels(data);
      }
    } catch (error) {
      console.error('Failed to fetch available models:', error);
    }
  };

  // 获取当前配置
  const fetchCurrentConfig = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/llm/current-config');
      if (response.ok) {
        const data = await response.json();
        setCurrentConfig(data);
      }
    } catch (error) {
      console.error('Failed to fetch current config:', error);
    }
  };

  // 获取任务类型
  const fetchTaskTypes = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/llm/task-types');
      if (response.ok) {
        const data = await response.json();
        setTaskTypes(data);
      }
    } catch (error) {
      console.error('Failed to fetch task types:', error);
    }
  };

  // 获取模型预设
  const fetchModelPresets = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/llm/presets');
      if (response.ok) {
        const data = await response.json();
        setModelPresets(data);
      }
    } catch (error) {
      console.error('Failed to fetch model presets:', error);
    }
  };

  // 应用预设配置
  const handleApplyPreset = async (presetId: string) => {
    setIsApplyingPreset(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/llm/apply-preset?preset_id=${presetId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const result = await response.json();
        await fetchCurrentConfig(); // 刷新当前配置
        alert(`预设配置"${result.preset_id}"应用成功！`);
      } else {
        const error = await response.json();
        alert(`应用失败: ${error.detail}`);
      }
    } catch (error) {
      alert('应用失败，请重试');
    } finally {
      setIsApplyingPreset(false);
    }
  };

  // 初始化数据
  useEffect(() => {
    if (isOpen) {
      setIsLoading(true);
      Promise.all([
        fetchAvailableModels(),
        fetchCurrentConfig(),
        fetchTaskTypes(),
        fetchModelPresets()
      ]).finally(() => {
        setIsLoading(false);
      });
    }
  }, [isOpen]);

  // 设置模型
  const handleSetModel = async (taskType: string, modelId: string) => {
    setIsSaving(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/llm/set-model', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          task_type: taskType,
          model_id: modelId,
        }),
      });

      if (response.ok) {
        await fetchCurrentConfig(); // 刷新配置
        alert('模型设置成功！');
      } else {
        const error = await response.json();
        alert(`设置失败: ${error.detail}`);
      }
    } catch (error) {
      alert('设置失败，请重试');
    } finally {
      setIsSaving(false);
    }
  };

  // 测试模型
  const handleTestModel = async (modelId: string) => {
    setIsTestingModel(true);
    setTestResult('');
    try {
      const response = await fetch(`http://localhost:8000/api/v1/llm/test-model?model_id=${modelId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        setTestResult(data.result);
      } else {
        const error = await response.json();
        setTestResult(`测试失败: ${error.detail}`);
      }
    } catch (error) {
      setTestResult('测试失败，请重试');
    } finally {
      setIsTestingModel(false);
    }
  };

  // 获取提供商颜色
  const getProviderColor = (provider: string) => {
    const colors = {
      'openai': 'bg-green-100 text-green-800',
      'anthropic': 'bg-orange-100 text-orange-800',
      'google': 'bg-blue-100 text-blue-800',
      'meta': 'bg-purple-100 text-purple-800',
      'mistral': 'bg-red-100 text-red-800',
      'cohere': 'bg-indigo-100 text-indigo-800',
    };
    return colors[provider as keyof typeof colors] || 'bg-gray-100 text-gray-800';
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg w-full max-w-6xl max-h-[90vh] overflow-hidden">
        {/* 标题栏 */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <CpuChipIcon />
            <h2 className="text-2xl font-bold text-gray-900">LLM模型管理</h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <XIcon />
          </button>
        </div>

        {/* 标签导航 */}
        <div className="border-b border-gray-200">
          <nav className="flex px-6">
            <button
              onClick={() => setActiveTab('config')}
              className={`py-4 px-4 border-b-2 font-medium text-sm ${
                activeTab === 'config'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <div className="flex items-center gap-2">
                <CogIcon />
                任务配置
              </div>
            </button>
            <button
              onClick={() => setActiveTab('presets')}
              className={`py-4 px-4 border-b-2 font-medium text-sm ${
                activeTab === 'presets'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <div className="flex items-center gap-2">
                <SparklesIcon />
                预设配置
              </div>
            </button>
            <button
              onClick={() => setActiveTab('models')}
              className={`py-4 px-4 border-b-2 font-medium text-sm ${
                activeTab === 'models'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <div className="flex items-center gap-2">
                <SparklesIcon />
                模型库
              </div>
            </button>
            <button
              onClick={() => setActiveTab('test')}
              className={`py-4 px-4 border-b-2 font-medium text-sm ${
                activeTab === 'test'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <div className="flex items-center gap-2">
                <PlayIcon />
                模型测试
              </div>
            </button>
          </nav>
        </div>

        {/* 内容区域 */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-200px)]">
          {isLoading ? (
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              <span className="ml-3 text-gray-600">正在加载模型信息...</span>
            </div>
          ) : (
            <>
              {/* 任务配置标签 */}
              {activeTab === 'config' && (
                <div className="space-y-6">
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                    <h3 className="font-medium text-blue-900 mb-2">配置说明</h3>
                    <p className="text-blue-700 text-sm">
                      为不同的任务类型选择最适合的AI模型。每种模型都有其独特的优势，选择合适的模型可以显著提升生成质量。
                    </p>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {taskTypes.map((taskType) => {
                      const currentModel = currentConfig.find(c => c.task_type === taskType.value);
                      const modelInfo = availableModels.find(m => m.model_id === currentModel?.model_id);
                      
                      return (
                        <div key={taskType.value} className="bg-white border border-gray-200 rounded-lg p-4">
                          <div className="flex items-center justify-between mb-3">
                            <h4 className="font-medium text-gray-900">{taskType.name}</h4>
                            <span className={`text-xs px-2 py-1 rounded ${
                              modelInfo ? getProviderColor(modelInfo.provider) : 'bg-gray-100 text-gray-600'
                            }`}>
                              {modelInfo?.provider.toUpperCase() || 'UNKNOWN'}
                            </span>
                          </div>
                          
                          <p className="text-sm text-gray-600 mb-3">{taskType.description}</p>
                          
                          <div className="mb-3">
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                              当前模型
                            </label>
                            <select
                              value={currentModel?.model_id || ''}
                              onChange={(e) => handleSetModel(taskType.value, e.target.value)}
                              disabled={isSaving}
                              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
                            >
                              {availableModels.map((model) => (
                                <option key={model.model_id} value={model.model_id}>
                                  {model.name} ({model.provider})
                                </option>
                              ))}
                            </select>
                          </div>
                          
                          {modelInfo && (
                            <div className="bg-gray-50 rounded-md p-3">
                              <div className="text-xs text-gray-600 mb-1">模型优势：</div>
                              <div className="flex flex-wrap gap-1">
                                {modelInfo.strengths.map((strength, index) => (
                                  <span key={index} className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                                    {strength}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* 预设配置标签 */}
              {activeTab === 'presets' && (
                <div className="space-y-6">
                  <div className="bg-gradient-to-r from-purple-50 to-pink-50 border border-purple-200 rounded-lg p-4">
                    <h3 className="font-medium text-purple-900 mb-2">预设配置</h3>
                    <p className="text-purple-700 text-sm">
                      选择适合您需求的预设配置方案，一键切换所有任务的模型设置。
                    </p>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {modelPresets.map((preset) => (
                      <div key={preset.id} className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                        <div className="flex items-center justify-between mb-3">
                          <div className="flex items-center gap-2">
                            <span className="text-2xl">{preset.icon}</span>
                            <h4 className="font-medium text-gray-900">{preset.name}</h4>
                          </div>
                        </div>
                        
                        <p className="text-sm text-gray-600 mb-3">{preset.description}</p>
                        
                        <div className="mb-3">
                          <div className="text-xs text-gray-600 mb-1">优势:</div>
                          <div className="flex flex-wrap gap-1">
                            {preset.strengths.map((strength, index) => (
                              <span key={index} className="text-xs bg-purple-100 text-purple-800 px-2 py-1 rounded">
                                {strength}
                              </span>
                            ))}
                          </div>
                        </div>
                        
                        <div className="mb-3">
                          <div className="text-xs text-gray-600 mb-1">配置详情:</div>
                          <div className="bg-gray-50 rounded-md p-2 max-h-20 overflow-y-auto">
                            {Object.entries(preset.config).map(([task, model]) => {
                              const taskType = taskTypes.find(t => t.value === task);
                              const modelInfo = availableModels.find(m => m.model_id === model);
                              return (
                                <div key={task} className="flex justify-between text-xs mb-1">
                                  <span className="text-gray-600">{taskType?.name || task}:</span>
                                  <span className="font-medium">{modelInfo?.name || model}</span>
                                </div>
                              );
                            })}
                          </div>
                        </div>
                        
                        <button
                          onClick={() => handleApplyPreset(preset.id)}
                          disabled={isApplyingPreset}
                          className="w-full px-3 py-2 bg-purple-600 text-white text-sm rounded-md hover:bg-purple-700 disabled:opacity-50"
                        >
                          {isApplyingPreset ? '应用中...' : '应用配置'}
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 模型库标签 */}
              {activeTab === 'models' && (
                <div className="space-y-6">
                  <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                    <h3 className="font-medium text-green-900 mb-2">模型库</h3>
                    <p className="text-green-700 text-sm">
                      浏览所有可用的AI模型，了解它们的特点和优势。
                    </p>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {availableModels.map((model) => (
                      <div key={model.model_id} className="bg-white border border-gray-200 rounded-lg p-4">
                        <div className="flex items-center justify-between mb-2">
                          <h4 className="font-medium text-gray-900">{model.name}</h4>
                          <span className={`text-xs px-2 py-1 rounded ${getProviderColor(model.provider)}`}>
                            {model.provider.toUpperCase()}
                          </span>
                        </div>
                        
                        <p className="text-sm text-gray-600 mb-3">{model.description}</p>
                        
                        <div className="space-y-2 mb-3">
                          <div className="flex justify-between text-xs">
                            <span className="text-gray-500">最大Token:</span>
                            <span className="font-medium">{model.max_tokens.toLocaleString()}</span>
                          </div>
                          <div className="flex justify-between text-xs">
                            <span className="text-gray-500">温度:</span>
                            <span className="font-medium">{model.temperature}</span>
                          </div>
                          <div className="flex justify-between text-xs">
                            <span className="text-gray-500">成本/1K Token:</span>
                            <span className="font-medium">${model.cost_per_1k_tokens.toFixed(4)}</span>
                          </div>
                        </div>
                        
                        <div className="mb-3">
                          <div className="text-xs text-gray-600 mb-1">优势:</div>
                          <div className="flex flex-wrap gap-1">
                            {model.strengths.map((strength, index) => (
                              <span key={index} className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                                {strength}
                              </span>
                            ))}
                          </div>
                        </div>
                        
                        <button
                          onClick={() => handleTestModel(model.model_id)}
                          disabled={isTestingModel}
                          className="w-full px-3 py-2 bg-blue-600 text-white text-sm rounded-md hover:bg-blue-700 disabled:opacity-50"
                        >
                          {isTestingModel ? '测试中...' : '测试模型'}
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* 模型测试标签 */}
              {activeTab === 'test' && (
                <div className="space-y-6">
                  <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
                    <h3 className="font-medium text-purple-900 mb-2">模型测试</h3>
                    <p className="text-purple-700 text-sm">
                      测试不同模型的生成效果，选择最适合您需求的模型。
                    </p>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="space-y-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          选择模型
                        </label>
                        <select
                          value={selectedModel}
                          onChange={(e) => setSelectedModel(e.target.value)}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        >
                          <option value="">请选择模型</option>
                          {availableModels.map((model) => (
                            <option key={model.model_id} value={model.model_id}>
                              {model.name} ({model.provider})
                            </option>
                          ))}
                        </select>
                      </div>

                      <button
                        onClick={() => selectedModel && handleTestModel(selectedModel)}
                        disabled={!selectedModel || isTestingModel}
                        className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
                      >
                        {isTestingModel ? '测试中...' : '开始测试'}
                      </button>
                    </div>

                    <div className="space-y-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          测试结果
                        </label>
                        <div className="min-h-[200px] p-3 border border-gray-300 rounded-md bg-gray-50">
                          {testResult ? (
                            <div className="text-sm text-gray-700 whitespace-pre-wrap">
                              {testResult}
                            </div>
                          ) : (
                            <div className="text-sm text-gray-500 italic">
                              选择模型并点击测试按钮查看结果
                            </div>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </>
          )}
        </div>

        {/* 底部按钮 */}
        <div className="flex justify-end gap-3 p-6 border-t border-gray-200">
          <button
            onClick={onClose}
            className="px-4 py-2 text-gray-600 border border-gray-300 rounded-md hover:bg-gray-50"
          >
            关闭
          </button>
        </div>
      </div>
    </div>
  );
} 