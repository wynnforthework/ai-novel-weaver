import React, { useState, useEffect } from 'react';
import { apiGet } from '../../../lib/api-config';

interface Novel {
  id: number;
  title: string;
}

interface AgentDataViewerProps {
  novel: Novel;
}

interface AgentData {
  id: number;
  data_key: string;
  content: any;
  version: number;
  created_at: string;
  updated_at: string;
}

interface AgentSession {
  id: number;
  session_type: string;
  agent_type: string;
  status: string;
  input_data: any;
  output_data: any;
  error_message?: string;
  execution_time?: number;
  created_at: string;
  completed_at?: string;
}

export default function AgentDataViewer({ novel }: AgentDataViewerProps) {
  const [agentData, setAgentData] = useState<any>({});
  const [agentSessions, setAgentSessions] = useState<AgentSession[]>([]);
  const [agentTypes, setAgentTypes] = useState<any>({});
  const [isLoading, setIsLoading] = useState(false);
  const [activeAgent, setActiveAgent] = useState<string>('');
  const [activeTab, setActiveTab] = useState<'data' | 'sessions'>('data');

  // 获取智能体数据
  const fetchAgentData = async () => {
    setIsLoading(true);
    try {
      const data = await apiGet(`/api/v1/novels/${novel.id}/agent-data`);
      setAgentData(data.agent_data || {});
      
      // 设置默认选中的智能体
      const agents = Object.keys(data.agent_data || {});
      if (agents.length > 0 && !activeAgent) {
        setActiveAgent(agents[0]);
      }
    } catch (error) {
      console.error('Failed to fetch agent data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // 获取智能体会话
  const fetchAgentSessions = async () => {
    try {
      const data = await apiGet(`/api/v1/novels/${novel.id}/agent-sessions`);
      setAgentSessions(data.sessions || []);
    } catch (error) {
      console.error('Failed to fetch agent sessions:', error);
    }
  };

  // 获取智能体类型信息
  const fetchAgentTypes = async () => {
    try {
      const data = await apiGet('/api/v1/agent-types');
      setAgentTypes(data);
    } catch (error) {
      console.error('Failed to fetch agent types:', error);
    }
  };

  useEffect(() => {
    fetchAgentData();
    fetchAgentSessions();
    fetchAgentTypes();
  }, [novel.id]);

  const getAgentTypeName = (agentType: string) => {
    return agentTypes.agent_types?.[agentType] || agentType;
  };

  const getDataTypeName = (dataType: string) => {
    return agentTypes.data_types?.[dataType] || dataType;
  };

  const getStatusBadgeColor = (status: string) => {
    switch (status) {
      case 'completed': return 'bg-green-100 text-green-800 border-green-200';
      case 'failed': return 'bg-red-100 text-red-800 border-red-200';
      case 'running': return 'bg-blue-100 text-blue-800 border-blue-200';
      case 'pending': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const formatExecutionTime = (time?: number) => {
    if (!time) return '未知';
    if (time < 1000) return `${time}ms`;
    return `${(time / 1000).toFixed(2)}s`;
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">加载智能体数据中...</div>
      </div>
    );
  }

  const agentList = Object.keys(agentData);

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">智能体数据管理</h3>
      
      <div className="w-full">
        <div className="flex border-b border-gray-200 mb-4">
          <button
            onClick={() => setActiveTab('data')}
            className={`px-4 py-2 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'data'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            智能体数据
          </button>
          <button
            onClick={() => setActiveTab('sessions')}
            className={`px-4 py-2 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'sessions'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            执行历史
          </button>
        </div>
        
        {activeTab === 'data' && (
          <div>
            {agentList.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                <div className="text-4xl mb-2">🤖</div>
                <p>暂无智能体数据</p>
                <p className="text-sm">智能体数据将在一键成书或章节创建时生成</p>
              </div>
            ) : (
              <div className="flex space-x-6">
                <div className="w-64 space-y-2">
                  {agentList.map((agentType) => (
                    <button
                      key={agentType}
                      onClick={() => setActiveAgent(agentType)}
                      className={`w-full text-left p-3 rounded-lg transition-colors ${
                        activeAgent === agentType
                          ? 'bg-blue-50 border border-blue-200 text-blue-700'
                          : 'bg-gray-50 hover:bg-gray-100 text-gray-700'
                      }`}
                    >
                      <div className="font-medium">{getAgentTypeName(agentType)}</div>
                      <div className="text-sm opacity-75">
                        {Object.keys(agentData[agentType]).length} 个数据类型
                      </div>
                    </button>
                  ))}
                </div>

                <div className="flex-1">
                  {activeAgent && agentData[activeAgent] ? (
                    <div className="max-h-96 overflow-y-auto space-y-4">
                      {Object.entries(agentData[activeAgent]).map(([dataType, typeData]: [string, any]) => (
                        <div key={dataType} className="border border-gray-200 rounded-lg bg-white shadow-sm">
                          <div className="p-4 border-b border-gray-200">
                            <h3 className="text-lg font-semibold text-gray-800">
                              {getDataTypeName(dataType)}
                            </h3>
                          </div>
                          <div className="p-4">
                            {Object.entries(typeData).map(([key, item]: [string, any]) => (
                              <div key={key} className="mb-4 last:mb-0">
                                <div className="flex items-center justify-between mb-2">
                                  <h4 className="font-medium text-gray-700">
                                    {key === 'default' ? '默认数据' : key}
                                  </h4>
                                  <div className="flex items-center space-x-2 text-sm text-gray-500">
                                    <span>版本 {item.version}</span>
                                    <span>•</span>
                                    <span>{new Date(item.updated_at).toLocaleString()}</span>
                                  </div>
                                </div>
                                <div className="bg-gray-50 p-3 rounded-lg">
                                  <pre className="text-sm overflow-auto max-h-64 whitespace-pre-wrap">
                                    {JSON.stringify(item.content, null, 2)}
                                  </pre>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-8 text-gray-500">
                      请选择一个智能体查看数据
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        )}
        
        {activeTab === 'sessions' && (
          <div className="mt-4">
            {agentSessions.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                <div className="text-4xl mb-2">📋</div>
                <p>暂无执行历史</p>
              </div>
            ) : (
              <div className="max-h-96 overflow-y-auto">
                <div className="space-y-3">
                  {agentSessions.map((session) => (
                    <div key={session.id} className="border border-gray-200 rounded-lg bg-white shadow-sm">
                      <div className="p-4">
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex items-center space-x-2">
                            <h4 className="font-medium text-gray-800">
                              {getAgentTypeName(session.agent_type)}
                            </h4>
                            <span className={`px-2 py-1 text-xs rounded-full border ${getStatusBadgeColor(session.status)}`}>
                              {session.status}
                            </span>
                          </div>
                          <div className="text-sm text-gray-500">
                            {new Date(session.created_at).toLocaleString()}
                          </div>
                        </div>
                        
                        <div className="text-sm text-gray-600 mb-2">
                          会话类型: {session.session_type}
                        </div>
                        
                        {session.execution_time && (
                          <div className="text-sm text-gray-600 mb-2">
                            执行时间: {formatExecutionTime(session.execution_time)}
                          </div>
                        )}
                        
                        {session.error_message && (
                          <div className="text-sm text-red-600 mb-2">
                            错误信息: {session.error_message}
                          </div>
                        )}
                        
                        {session.output_data && (
                          <details className="mt-2">
                            <summary className="cursor-pointer text-sm text-blue-600 hover:text-blue-800">
                              查看输出数据
                            </summary>
                            <pre className="mt-2 text-xs bg-gray-50 p-2 rounded overflow-auto max-h-32 whitespace-pre-wrap">
                              {JSON.stringify(session.output_data, null, 2)}
                            </pre>
                          </details>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
      
      <div className="mt-4 pt-4 border-t border-gray-200">
        <button 
          onClick={() => {
            fetchAgentData();
            fetchAgentSessions();
          }}
          className="px-3 py-1 text-sm border border-gray-300 rounded hover:bg-gray-50 transition-colors"
        >
          刷新数据
        </button>
      </div>
    </div>
  );
}
