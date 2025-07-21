'use client';

import React, { useState, useEffect } from 'react';

// 简单的SVG图标组件
const ChevronDownIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
  </svg>
);

const ChevronRightIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" clipRule="evenodd" />
  </svg>
);

const PlayIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
  </svg>
);

const CheckCircleIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
  </svg>
);

const XCircleIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
  </svg>
);

const ClockIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
  </svg>
);

const BrainIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M3 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
  </svg>
);

const FileTextIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4zm2 6a1 1 0 011-1h6a1 1 0 110 2H7a1 1 0 01-1-1zm1 3a1 1 0 100 2h6a1 1 0 100-2H7z" clipRule="evenodd" />
  </svg>
);

const UsersIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);

const GlobeIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM4.332 8.027a6.012 6.012 0 011.912-2.706C6.512 5.73 6.974 6 7.5 6A1.5 1.5 0 019 7.5V8a2 2 0 004 0 2 2 0 011.523-1.943A5.977 5.977 0 0116 10c0 .34-.028.675-.083 1H15a2 2 0 00-2 2v2.197A5.973 5.973 0 0110 16v-2a2 2 0 00-2-2 2 2 0 01-2-2 2 2 0 00-1.668-1.973z" clipRule="evenodd" />
  </svg>
);

const BookOpenIcon = () => (
  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
    <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z" />
    <path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z" clipRule="evenodd" />
  </svg>
);

interface PipelineExecutionData {
  novel_id: number;
  execution_data: Record<string, any>;
  last_updated: string;
}

interface ExecutionStep {
  stage: string;
  agent: string;
  inputs: any;
  result: any;
  executed_at: string;
  success: boolean;
}

const PipelineExecutionView: React.FC<{ novelId: number }> = ({ novelId }) => {
  const [executionData, setExecutionData] = useState<PipelineExecutionData | null>(null);
  const [loading, setLoading] = useState(false);
  const [expandedSteps, setExpandedSteps] = useState<Set<string>>(new Set());
  const [activeTab, setActiveTab] = useState<string>('');

  const fetchExecutionData = async (retryCount = 0) => {
    const maxRetries = 3;
    setLoading(true);

    try {
      // 创建AbortController用于超时控制
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 15000); // 15秒超时

      const response = await fetch(`/api/v1/novels/${novelId}/pipeline/execution-data`, {
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
        },
      });

      clearTimeout(timeoutId);

      if (response.ok) {
        const data = await response.json();
        setExecutionData(data);
        console.log(`✅ 流水线执行数据获取成功: ${data.execution_data ? Object.keys(data.execution_data).length : 0} 个步骤`);
      } else if (response.status === 404) {
        // 404可能意味着数据还没有生成，这是正常的
        console.log(`📝 流水线执行数据尚未生成 (小说ID: ${novelId})`);
        setExecutionData({
          novel_id: novelId,
          execution_data: {},
          last_updated: new Date().toISOString()
        });
      } else {
        console.error(`❌ 流水线执行数据获取失败: ${response.status} ${response.statusText}`);

        // 如果是服务器错误且还有重试次数，则重试
        if (response.status >= 500 && retryCount < maxRetries) {
          console.log(`🔄 重试获取流水线执行数据 (${retryCount + 1}/${maxRetries})`);
          setTimeout(() => fetchExecutionData(retryCount + 1), 2000); // 2秒后重试
          return;
        }
      }
    } catch (error) {
      if (error instanceof Error && error.name === 'AbortError') {
        console.error('❌ 获取流水线执行数据超时');
      } else {
        console.error('❌ 获取流水线执行数据失败:', error);

        // 如果是网络错误且还有重试次数，则重试
        if (retryCount < maxRetries) {
          console.log(`🔄 重试获取流水线执行数据 (${retryCount + 1}/${maxRetries})`);
          setTimeout(() => fetchExecutionData(retryCount + 1), 2000); // 2秒后重试
          return;
        }
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchExecutionData();
    // 每5秒刷新一次数据，以便及时获取新的执行步骤
    const interval = setInterval(fetchExecutionData, 5000);
    return () => clearInterval(interval);
  }, [novelId]);

  const toggleStepExpansion = (stepKey: string) => {
    const newExpanded = new Set(expandedSteps);
    if (newExpanded.has(stepKey)) {
      newExpanded.delete(stepKey);
    } else {
      newExpanded.add(stepKey);
    }
    setExpandedSteps(newExpanded);
  };

  const getAgentIcon = (agentName: string) => {
    const iconMap: Record<string, React.ReactNode> = {
      'StoryBlueprintAgent': <BookOpenIcon />,
      'ArcOutlineAgent': <FileTextIcon />,
      'SummaryAgent': <FileTextIcon />,
      'ContentAgent': <FileTextIcon />,
      'WorldStateAgent': <GlobeIcon />,
      'CharacterAgent': <UsersIcon />,
      'GenericValidatorAgent': <CheckCircleIcon />,
      'WorldConsistencyValidatorAgent': <CheckCircleIcon />,
      'VoiceConsistencyValidatorAgent': <CheckCircleIcon />,
      'LogicValidatorAgent': <CheckCircleIcon />,
      'GenericImproveAgent': <BrainIcon />,
      'ReaderEngagementAgent': <BrainIcon />,
      'StyleMonitorAgent': <BrainIcon />
    };
    return iconMap[agentName] || <BrainIcon />;
  };

  const getStageColor = (stage: string) => {
    const colorMap: Record<string, string> = {
      'blueprint': 'bg-blue-100 text-blue-800',
      'arc_outline': 'bg-green-100 text-green-800',
      'chapter_summary': 'bg-yellow-100 text-yellow-800',
      'chapter_content': 'bg-purple-100 text-purple-800',
      'validation': 'bg-orange-100 text-orange-800',
      'improvement': 'bg-pink-100 text-pink-800',
      'memory_update': 'bg-indigo-100 text-indigo-800',
      'evaluation': 'bg-red-100 text-red-800'
    };
    return colorMap[stage] || 'bg-gray-100 text-gray-800';
  };

  const formatExecutionTime = (timestamp: string) => {
    return new Date(timestamp).toLocaleString('zh-CN');
  };

  const renderStepContent = (step: ExecutionStep) => {
    const isExpanded = expandedSteps.has(`${step.stage}_${step.agent}`);

    return (
      <div key={`${step.stage}_${step.agent}`} className="border rounded-lg mb-4">
        <div 
          className="p-4 cursor-pointer hover:bg-gray-50 flex items-center justify-between"
          onClick={() => toggleStepExpansion(`${step.stage}_${step.agent}`)}
        >
          <div className="flex items-center space-x-3">
            {getAgentIcon(step.agent)}
            <div>
              <h4 className="font-medium">{step.agent}</h4>
              <p className="text-sm text-gray-600">{step.stage}</p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStageColor(step.stage)}`}>
              {step.stage}
            </span>
            {step.success ? (
              <div className="w-5 h-5 text-green-500">
                <CheckCircleIcon />
              </div>
            ) : (
              <div className="w-5 h-5 text-red-500">
                <XCircleIcon />
              </div>
            )}
            {isExpanded ? (
              <ChevronDownIcon />
            ) : (
              <ChevronRightIcon />
            )}
          </div>
        </div>
        
        {isExpanded && (
          <div className="px-4 pb-4">
            <div className="text-sm text-gray-500 mb-2">
              执行时间: {formatExecutionTime(step.executed_at)}
            </div>
            
            <div className="w-full">
              <div className="flex border-b border-gray-200 mb-4">
                <button
                  onClick={() => setActiveTab(`${step.stage}_${step.agent}_result`)}
                  className={`px-4 py-2 text-sm font-medium ${
                    activeTab === `${step.stage}_${step.agent}_result`
                      ? 'border-b-2 border-blue-500 text-blue-600'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}
                >
                  执行结果
                </button>
                <button
                  onClick={() => setActiveTab(`${step.stage}_${step.agent}_inputs`)}
                  className={`px-4 py-2 text-sm font-medium ${
                    activeTab === `${step.stage}_${step.agent}_inputs`
                      ? 'border-b-2 border-blue-500 text-blue-600'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}
                >
                  输入参数
                </button>
                <button
                  onClick={() => setActiveTab(`${step.stage}_${step.agent}_details`)}
                  className={`px-4 py-2 text-sm font-medium ${
                    activeTab === `${step.stage}_${step.agent}_details`
                      ? 'border-b-2 border-blue-500 text-blue-600'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}
                >
                  详细信息
                </button>
              </div>
              
              {activeTab === `${step.stage}_${step.agent}_result` && (
                <div className="mt-4">
                  <div className="h-64 w-full rounded-md border p-4 overflow-auto">
                    <pre className="text-sm whitespace-pre-wrap">
                      {JSON.stringify(step.result, null, 2)}
                    </pre>
                  </div>
                </div>
              )}
              
              {activeTab === `${step.stage}_${step.agent}_inputs` && (
                <div className="mt-4">
                  <div className="h-64 w-full rounded-md border p-4 overflow-auto">
                    <pre className="text-sm whitespace-pre-wrap">
                      {JSON.stringify(step.inputs, null, 2)}
                    </pre>
                  </div>
                </div>
              )}
              
              {activeTab === `${step.stage}_${step.agent}_details` && (
                <div className="mt-4">
                  <div className="space-y-2">
                    <div>
                      <strong>阶段:</strong> {step.stage}
                    </div>
                    <div>
                      <strong>智能体:</strong> {step.agent}
                    </div>
                    <div>
                      <strong>状态:</strong> {step.success ? '成功' : '失败'}
                    </div>
                    <div>
                      <strong>执行时间:</strong> {formatExecutionTime(step.executed_at)}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    );
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-md border">
        <div className="p-6 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center space-x-2">
            <ClockIcon />
            <span>流水线执行监控</span>
          </h3>
        </div>
        <div className="p-6">
          <div className="flex items-center justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div>
            <span className="ml-2">加载中...</span>
          </div>
        </div>
      </div>
    );
  }

  if (!executionData) {
    return (
      <div className="bg-white rounded-lg shadow-md border">
        <div className="p-6 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center space-x-2">
            <ClockIcon />
            <span>流水线执行监控</span>
          </h3>
        </div>
        <div className="p-6">
          <div className="text-center py-8">
            <p className="text-gray-500 mb-4">暂无流水线执行数据</p>
            <button
              onClick={() => fetchExecutionData()}
              className="inline-flex items-center px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              <PlayIcon />
              <span className="ml-2">刷新数据</span>
            </button>
          </div>
        </div>
      </div>
    );
  }

  const steps = Object.entries(executionData.execution_data).map(([key, value]) => value as ExecutionStep);

  return (
    <div className="bg-white rounded-lg shadow-md border">
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <ClockIcon />
            <h3 className="text-lg font-semibold text-gray-900">流水线执行监控</h3>
          </div>
          <div className="flex items-center space-x-2">
            <span className="px-2 py-1 text-xs font-medium rounded-full bg-gray-100 text-gray-800">
              最后更新: {formatExecutionTime(executionData.last_updated)}
            </span>
            <button
              onClick={() => fetchExecutionData()}
              className="inline-flex items-center px-3 py-1 bg-blue-600 text-white text-sm font-medium rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              <PlayIcon />
              <span className="ml-2">刷新</span>
            </button>
          </div>
        </div>
      </div>
      <div className="p-6">
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-medium">执行步骤 ({steps.length})</h3>
            <div className="flex space-x-2">
              <button
                onClick={() => setExpandedSteps(new Set(steps.map(s => `${s.stage}_${s.agent}`)))}
                className="px-3 py-1 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                全部展开
              </button>
              <button
                onClick={() => setExpandedSteps(new Set())}
                className="px-3 py-1 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                全部收起
              </button>
            </div>
          </div>
          
          {steps.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              暂无执行步骤数据
            </div>
          ) : (
            <div className="space-y-2">
              {steps.map(renderStepContent)}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default PipelineExecutionView; 