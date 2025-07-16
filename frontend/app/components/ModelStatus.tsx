import React, { useState, useEffect } from 'react';

interface TaskModelConfig {
  task_type: string;
  model_id: string;
  model_name: string;
}

interface ModelStatusProps {
  className?: string;
}

export default function ModelStatus({ className = '' }: ModelStatusProps) {
  const [currentConfig, setCurrentConfig] = useState<TaskModelConfig[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // 获取当前配置
  const fetchCurrentConfig = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/llm/current-config');
      if (response.ok) {
        const data = await response.json();
        setCurrentConfig(data);
        setError(null);
      } else {
        setError('获取配置失败');
      }
    } catch (error) {
      console.error('Failed to fetch current config:', error);
      setError('网络错误');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchCurrentConfig();
    
    // 定期刷新配置（每30秒）
    const interval = setInterval(fetchCurrentConfig, 30000);
    return () => clearInterval(interval);
  }, []);

  // 获取主要任务的模型名称
  const getMainModelName = () => {
    if (isLoading) return '加载中...';
    if (error) return '配置错误';
    if (currentConfig.length === 0) return '未配置';

    // 优先显示创作相关的模型
    const creativeTasks = ['content_creation', 'chapter_writing', 'story_planning', 'character_development'];
    const creativeModel = currentConfig.find(config => 
      creativeTasks.includes(config.task_type)
    );
    
    if (creativeModel) {
      return creativeModel.model_name;
    }

    // 如果没有创作相关模型，显示第一个模型
    return currentConfig[0]?.model_name || '未配置';
  };

  // 获取提供商信息
  const getProviderInfo = () => {
    if (isLoading || error || currentConfig.length === 0) return null;
    
    const mainModel = currentConfig.find(config => 
      ['content_creation', 'chapter_writing', 'story_planning', 'character_development'].includes(config.task_type)
    ) || currentConfig[0];
    
    if (!mainModel) return null;
    
    // 从model_id中提取提供商信息
    const provider = mainModel.model_id.split('/')[0];
    return provider;
  };

  const provider = getProviderInfo();
  const modelName = getMainModelName();

  return (
    <div className={`flex items-center gap-2 text-sm ${className}`}>
      {isLoading ? (
        <div className="flex items-center gap-2 text-gray-500">
          <div className="w-3 h-3 border-2 border-gray-300 border-t-blue-600 rounded-full animate-spin"></div>
          <span>加载中...</span>
        </div>
      ) : error ? (
        <div className="flex items-center gap-2 text-red-500">
          <span>⚠️</span>
          <span>{error}</span>
        </div>
      ) : (
        <>
          {provider && (
            <span className={`px-2 py-1 rounded text-xs font-medium ${getProviderColor(provider)}`}>
              {provider}
            </span>
          )}
          <span className="text-gray-700 font-medium" title="当前主要模型">
            {modelName}
          </span>
        </>
      )}
    </div>
  );
}

// 获取提供商颜色
function getProviderColor(provider: string) {
  const colors = {
    'openai': 'bg-green-100 text-green-800',
    'anthropic': 'bg-orange-100 text-orange-800',
    'google': 'bg-blue-100 text-blue-800',
    'meta': 'bg-purple-100 text-purple-800',
    'mistral': 'bg-red-100 text-red-800',
    'cohere': 'bg-indigo-100 text-indigo-800',
    'thudm': 'bg-pink-100 text-pink-800',
    'moonshotai': 'bg-yellow-100 text-yellow-800',
    'switchpoint': 'bg-teal-100 text-teal-800',
    'mancer': 'bg-violet-100 text-violet-800',
    'undi95': 'bg-cyan-100 text-cyan-800',
    'gryphe': 'bg-emerald-100 text-emerald-800',
  };
  return colors[provider as keyof typeof colors] || 'bg-gray-100 text-gray-800';
} 